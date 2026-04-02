import httpx
import json
import os
import time

from pathlib import Path

from src.core.config import settings


FHIR_SERVER_URL = settings.CDC_FHIR_BASE_URL


try:
    SCRIPT_DIR = Path(os.path.dirname(__file__))
except NameError:
    SCRIPT_DIR = Path.cwd() 


ROOT_DIR = SCRIPT_DIR / "cxr_upload_example"
SHARED_RESOURCE_DIR = ROOT_DIR / "SharedResource"


def load_json_file(file_path):
    """讀取並回傳 JSON 檔案內容"""
    if not file_path.exists():
        print(f"  ✗ 錯誤: 找不到檔案 {file_path}")
        return None
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    except json.JSONDecodeError as e:
        print(f"  ✗ 錯誤: JSON 格式錯誤 - {file_path} - {e}")
        return None
    except Exception as e:
        print(f"  ✗ 錯誤: 讀取檔案時發生未知錯誤 - {file_path} - {e}")
        return None

def upload_fhir_resource(resource_type, resource_id, data, client):
    """使用指定的 Client 上傳單一 FHIR 資源"""
    url = f"{FHIR_SERVER_URL}{resource_type}/{resource_id}"
    headers = {"Content-Type": "application/fhir+json", "Accept": "application/fhir+json"}
    
    try:
        response = client.put(url, json=data, headers=headers, timeout=30.0)
        
        if response.status_code in [200, 201]:
            print(f"  ✓ 成功 ({response.status_code}): {resource_type}/{resource_id}")
            return True
        else:
            print(f"  ✗ 失敗 ({response.status_code}): {resource_type}/{resource_id}")
            print(f"    回應: {response.text[:200]}") 
            return False
    except httpx.RequestError as e:  
        print(f"  ✗ 嚴重錯誤: 上傳時發生網路或請求錯誤 - {e}")
        return False

def process_and_upload(file_path, client):
    """整合讀取、解析和上傳的單一檔案處理流程"""
    data = load_json_file(file_path)
    if data is None:
        return False

    resource_type = data.get('resourceType')
    resource_id = data.get('id')

    if not resource_type or not resource_id:
        print(f"  ✗ 錯誤: 檔案 {file_path} 缺少 'resourceType' 或 'id'")
        return False
        
    return upload_fhir_resource(resource_type, resource_id, data, client)

def main():
    """主程式：遍歷所有資料夾並上傳資源"""
    print("=" * 70)
    print("FHIR 資源批次上傳腳本 (使用 httpx)")
    print(f"目標伺服器: {FHIR_SERVER_URL}")
    print(f"根資料夾:   {ROOT_DIR}")
    print("=" * 70)

    if not ROOT_DIR.exists():
        print(f"!!! 嚴重錯誤: 根資料夾 '{ROOT_DIR}' 不存在。請檢查路徑。")
        return

    with httpx.Client(verify=False) as client:
        
        # 1. 上傳共用資源
        print("\n--- 步驟 1: 上傳共用資源 ---")
        shared_files = [
            SHARED_RESOURCE_DIR / "Organization.json",
            SHARED_RESOURCE_DIR / "Endpoint.json"
        ]
        shared_success = all(process_and_upload(f, client) for f in shared_files)
        
        if not shared_success:
            print("\n!!! 警告: 共用資源未能完全上傳成功，後續上傳可能因此失敗。")
        print("--- 共用資源上傳完畢 ---\n")
        
        time.sleep(1)

        # 2. 找出所有病患資料夾
        patient_dirs = [d for d in ROOT_DIR.iterdir() if d.is_dir() and d.name != "共用Resource"]
        
        if not patient_dirs:
            print("!! 找不到任何病患資料夾，程式結束。")
            return

        print(f"--- 步驟 2: 發現 {len(patient_dirs)} 個病患資料夾，開始逐一處理 ---\n")
        
        overall_summary = {'success': [], 'failed': []}

        # 3. 遍歷並上傳每個病患資料夾的資源
        for i, patient_dir in enumerate(patient_dirs, 1):
            print(f"[{i}/{len(patient_dirs)}] 處理資料夾: {patient_dir.name}")
            
            upload_order = [
                patient_dir / "Patient.json",
                patient_dir / "Encounter.json",
                patient_dir / "Procedure.json",
                patient_dir / "ImagingStudy.json",
                patient_dir / "DiagnosticReport.json"
            ]
            
            dir_success = True
            for file_path in upload_order:
                if not process_and_upload(file_path, client):
                    dir_success = False
            
            if dir_success:
                print(f"  -> 資料夾 {patient_dir.name} 所有資源成功上傳。\n")
                overall_summary['success'].append(patient_dir.name)
            else:
                print(f"  -> 資料夾 {patient_dir.name} 有部分或全部資源上傳失敗。\n")
                overall_summary['failed'].append(patient_dir.name)

            time.sleep(1) 

        # 4. 顯示最終總結
        print("=" * 70)
        print("所有上傳任務已完成，最終總結:")
        print(f"  - 成功資料夾 ({len(overall_summary['success'])} 個): {', '.join(overall_summary['success']) if overall_summary['success'] else '無'}")
        print(f"  - 失敗資料夾 ({len(overall_summary['failed'])} 個): {', '.join(overall_summary['failed']) if overall_summary['failed'] else '無'}")
        print("=" * 70)


if __name__ == "__main__":
    main()