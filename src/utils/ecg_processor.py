import numpy as np
import torch
import torch.nn.functional as F

from typing import Dict


def fhir_to_ecg_signals(fhir_json, max_len=5000):
    """
    從 FHIR Observation JSON 還原成 ecg_signals dict 格式
    { 'I': array([...]), 'II': array([...]), ... }
    只取前 max_len 點
    """
    reverse_mdc_mapping = {
        "131329": "I", "131330": "II", "131389": "III",
        "131390": "aVR", "131391": "aVL", "131392": "aVF",
        "131331": "V1", "131332": "V2", "131333": "V3",
        "131334": "V4", "131335": "V5", "131336": "V6",
    }
    
    lead_order = ['I', 'II', 'III', 'aVR', 'aVL', 'aVF',
                  'V1', 'V2', 'V3', 'V4', 'V5', 'V6']

    # 初始化矩陣
    restored_matrix = np.zeros((12, max_len), dtype=np.float32)

    components = fhir_json.get("component", [])

    for comp in components:
        coding = comp.get("code", {}).get("coding", [{}])[0]
        code = coding.get("code")
        
        if code in reverse_mdc_mapping:
            lead_name = reverse_mdc_mapping[code]
            row_idx = lead_order.index(lead_name)
            
            sampled_data = comp.get("valueSampledData", {})
            data_str = sampled_data.get("data", "")
            
            if data_str:
                data_array = np.fromstring(data_str, sep=' ', dtype=np.float32)
                restored_matrix[row_idx, :] = data_array[:max_len]  # 只取前 max_len 點

    # 轉成 dict 格式
    ecg_signals_dict = {lead_order[i]: restored_matrix[i, :] for i in range(12)}
    
    return ecg_signals_dict


class ECGFilter():
  
    def __init__(
        self,
        len_crop = 4096, start_val = None, filter_times_range = [1, 2],
        high_val = 0.05, low_val = 40, aug_resize = True,
        high_fold = 1.1, low_fold = 0.9, aug_zoom = True,
        zoom = 0.2, aug_error = True, error = torch.exp(torch.randn(1) * 0.5 - 1)
    ): 
        self.len_crop = len_crop
        self.start_val = start_val
        self.filter_times_range = filter_times_range
        self.high_val = high_val
        self.low_val = low_val
        self.aug_resize = aug_resize
        self.high_fold = high_fold
        self.low_fold = low_fold
        self.aug_zoom = aug_zoom
        self.zoom = zoom
        self.aug_error = aug_error
        self.error = error
        
    def _sinc(self, x, f):
        """Handle the case where x == 0"""
        return torch.where(x == 0, 2 * torch.pi * f, torch.sin(2 * torch.pi * f * x) / x)
    
    def _blackman(self, m):
        """Generate the Blackman window"""
        indices = torch.arange(0, m+1, dtype=torch.float64)
        return 0.42 - 0.5 * torch.cos(2 * torch.pi * indices / m) + 0.08 * torch.cos(4 * torch.pi * indices / m)
        
    def _wlpf(self, y, t, f):
        m = min(len(y) // 2, 500)
        
        # Generate the sinc kernel
        rk = self._sinc(torch.arange(-m, m+1, dtype=torch.float64), f * t)
        
        # Apply the Blackman window
        bk = self._blackman(2 * m) * rk

        # Pad the filter with zeros to match the length of the input signal
        k = torch.cat([bk, torch.zeros(len(y) - len(bk), dtype=torch.float64)])
        
        # Convolve y with the filter kernel using FFT
        fy = torch.fft.ifft(torch.fft.fft(k) * torch.fft.fft(y)).real * len(y)
        
        return fy
    
    def ecg_filter(self, ori, high_pass = 0.05, low_pass = 40, eps = 1e-5):
        
        # Add random noise to the original signal
        ori = ori + torch.empty(len(ori)).uniform_(-eps, eps)
        
        # Get mean and sd
        ori_m = torch.mean(ori)
        ori_s = torch.std(ori)
        
        # Standardize
        dat = (ori - ori_m) / ori_s
        
        # Filter high frequency noise
        fdat = self._wlpf(y = dat, t = 1/500, f = low_pass) # c(40, 100, 150)
        fdat = (fdat - torch.mean(fdat)) / torch.std(fdat)
        
        # Isolate respiration bias (high-pass filter)
        rdat = self._wlpf(y = dat, t = 1/500, f = high_pass)
        rdat = (rdat - torch.mean(rdat)) / torch.std(rdat)
        
        # Subtract respiration bias from ECG signal
        edat = fdat - rdat
        edat = edat * ori_s
        
        return edat
    
    def _random_filter(self, raw_ecg = None):
        
        ecg = torch.tensor(raw_ecg.loc[:4999, :].values.copy())
            
        for j in range(12):
            ecg[:,j] = self.ecg_filter(ori = ecg[:,j], high_pass = self.high_val, low_pass = self.low_val)

        ecg = ecg * 5
            
        return ecg
      
    def _random_crop(self, array, resize=True, low_fold=0.9, high_fold=1.1, len_crop=1024):
        """
        Parameters:
        - array: Input tensor, assumed to be of shape [D, H, W] (depth, height, width)
        - resize: Whether to resize the tensor
        - low_fold, high_fold: Range for random resizing factor
        - len_crop: Length of the crop to return

        Returns:
        - Cropped tensor of shape [len_crop, H, W]
        """
        
        d = array.shape[1]
        
        if resize:
            # Generate a random resizing factor
            random_size = int(float(d) * torch.empty(1).uniform_(low_fold, high_fold).item())
            
            # Resize along the depth dimension only
            reshaped_array = array.permute(0, 2, 1)  # (1, 12, 5000)
            
            # Interpolation resizing
            resized_array = F.interpolate(
                reshaped_array, 
                size=random_size, 
                mode='linear', 
                align_corners=False
            )  # (1, 12, random_size)
            
            # Restore the original dimensional order (batch, length, channels)
            resized_array = resized_array.permute(0, 2, 1)
            
            # Perform random cropping
            start_idx = torch.randint(0, random_size - len_crop + 1, (1,)).item()
            resized_array = resized_array[:,start_idx:start_idx + len_crop,]
            return resized_array

        else:
            # Directly perform random cropping without resizing
            start_idx = torch.randint(0, d - len_crop + 1, (1,)).item()
            return array[start_idx:start_idx + len_crop, :, :]  
        
    def run(self, raw_ecg=None):
        ecg = self._random_filter(raw_ecg)
        return ecg.unsqueeze(0)