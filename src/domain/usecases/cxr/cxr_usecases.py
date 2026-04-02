import base64
import os

from typing import Any, Dict, List

from src.domain.entities.cxr import CXREntity, CXRRiskItem
from src.domain.usecases.cxr.interface.cxr_interface import IAIInterface, ICXRInterface


class CXRUseCases:
    def __init__(self, cxr_interface: ICXRInterface, ai_interface: IAIInterface):
        self._cxr_interface = cxr_interface
        self._ai_interface = ai_interface

    async def get_cxr_bundle(self, id_card: str, fhirserver_path: str) -> Dict[str, Any]:
        return await self._cxr_interface.get_cxr_bundle(id_card, fhirserver_path)

    async def get_aicxr_results(self, fhir_data: Dict[str, Any]) -> List[CXREntity]:
        
        instances = self._extract_chest_instances(fhir_data)
        
        final_results = []

        for inst in instances:
            image_path = None
            try:
                # Step 1: 下載影像
                image_path = await self._cxr_interface.download_image(
                    inst["study_uid"], 
                    inst["series_uid"], 
                    inst["instance_uid"], 
                    inst["endpoint"]
                )
                if not image_path:
                    continue

                # Step 2: 提取影像特徵
                features = await self._ai_interface.extract_features(image_path)
                if not features:
                    continue

                # Step 3: AI 預測風險
                risk_data = await self._ai_interface.predict_risk(features)
                if not risk_data:
                    continue

                # Step 4: 解析風險結果
                entity = self._parse_and_build_entity(image_path, risk_data)
                final_results.append(entity)

            finally:
                # Step 5: 清理暫存影像
                if image_path and os.path.exists(image_path):
                    os.remove(image_path)

        return final_results

    def _extract_chest_instances(self, bundle: Dict[str, Any]) -> List[Dict[str, str]]:
        """從 FHIR Bundle 中提取 Chest 影像實例及 endpoint"""
        
        results = []
        
        endpoint = None

        for entry in bundle.get("entry", []):
            resource = entry.get("resource", {})
            if resource.get("resourceType") == "Endpoint" and \
               resource.get("connectionType", {}).get("code") == "dicom-wado-rs":
                endpoint = resource.get("address")
                break

        for entry in bundle.get("entry", []):
            res = entry.get("resource", {})
            if res.get("resourceType") != "ImagingStudy":
                continue

            study_uid = next(
                (i["value"] for i in res.get("identifier", [])
                 if any(c["code"] == "SIUID" for c in i.get("type", {}).get("coding", []))),
                None
            )
            if not study_uid:
                continue

            for series in res.get("series", []):
                if series.get("description") != "Chest":
                    continue
                series_uid = series.get("uid")
                for inst in series.get("instance", []):
                    results.append({
                        "study_uid": study_uid,
                        "series_uid": series_uid,
                        "instance_uid": inst.get("uid"),
                        "endpoint": endpoint
                    })

        return results

    def _parse_and_build_entity(self, image_path: str, risk_data: List[Dict[str, Any]]) -> Dict[str, Any]:

        with open(image_path, "rb") as f:
            img_b64 = base64.b64encode(f.read()).decode("utf-8")

        extracted_risk = []

        # --- T-score ---
        t_score_info = next(
            (r for r in risk_data
            if r.get("item") == "T-score" and r.get("category") == "DXA"),
            None
        )

        if t_score_info:
            value = float(t_score_info.get("value"))
            extracted_risk.append({
                "value": round(value, 2),
                "item": t_score_info.get("item"),
                "risk": None
                # "risk": "Negative" if value > -2.5 else "Positive",
            })

        # --- Osteoporosis 骨鬆---
        osteoporosis_info = next(
            (r for r in risk_data
            if r.get("item") == "Osteoporosis" and r.get("category") == "DXA"),
            None
        )

        if osteoporosis_info:
            value = float(osteoporosis_info.get("value"))
            extracted_risk.append({
                "value": round(value, 2),
                "risk": "Positive" if osteoporosis_info.get("risk") == "High risk" else "Negative",
                # "risk": osteoporosis_info.get("risk"),
                "item": osteoporosis_info.get("item"),
            })
        
        # --- Pneumothorax 氣胸 >0.99 為高風險， ≤0.99 為低風險---
        pneumothorax_info = next(
            (r for r in risk_data
            if r.get("item") == "Pneumothorax" and r.get("category") == "RADIO"),
            None
        )

        if pneumothorax_info:
            value = float(pneumothorax_info.get("value"))
            extracted_risk.append({
                "value": round(value, 2),
                "risk": "Negative" if value <= 0.99 else "Positive",
                # "risk": pneumothorax_info.get("risk"),
                "item": pneumothorax_info.get("item"),
            })

        # --- Pleural effusion 肋膜積液 >0.53 為高風險，≤0.53為低風險---
        pleural_effusion_info = next(
            (r for r in risk_data
            if r.get("item") == "Pleural effusion" and r.get("category") == "RADIO"),
            None
        )

        if pleural_effusion_info:
            value = float(pleural_effusion_info.get("value"))
            extracted_risk.append({
                "value": round(value, 2),
                "risk": "Negative" if value <= 0.53 else "Positive",
                # "risk": pleural_effusion_info.get("risk"),
                "item": pleural_effusion_info.get("item"),
            })

        # --- Consolidation change 肺實質化 >0.77 為高風險 ，≤0.77 為低風險---
        consolidation_change_info = next(
            (r for r in risk_data
            if r.get("item") == "Consolidation change" and r.get("category") == "RADIO"),
            None
        )

        if consolidation_change_info:
            value = float(consolidation_change_info.get("value"))
            extracted_risk.append({
                "value": round(value, 2),
                "risk": "Negative" if value <= 0.77 else "Positive",
                # "risk": consolidation_change_info.get("risk"),
                "item": consolidation_change_info.get("item"),
            })

        return {
            "image_base64": img_b64,
            "ai_result": extracted_risk
        }