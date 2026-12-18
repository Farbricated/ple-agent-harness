import re
from typing import Dict, List, Any

def verify_physical_units(text: str) -> Dict[str, Any]:
    """
    Scans LLM output for physical quantities and flags mixed-unit errors.
    This acts as the deterministic pre-flight check before CAD/CSV submission.
    """
    pattern = r"(\d+\.?\d*)\s*(kN|N|kg|g|m|mm|cm|kPa|Pa|MPa)"
    matches = re.findall(pattern, text, re.IGNORECASE)
    
    extracted = {"force": [], "length": [], "pressure": []}
    issues = []
    
    for val, unit in matches:
        val = float(val)
        unit = unit.lower()
        
        if unit in ['kn', 'n']:
            extracted["force"].append((val, unit))
        elif unit in ['m', 'mm', 'cm']:
            extracted["length"].append((val, unit))
        elif unit in ['kpa', 'pa', 'mpa']:
            extracted["pressure"].append((val, unit))
            
    # Adversarial Check 1: Mixed Force Units
    force_units = set(u for _, u in extracted["force"])
    if len(force_units) > 1:
        issues.append("CRITICAL: Mixed force units detected (e.g., kN and N). Standardize to N.")
        
    # Adversarial Check 2: Mixed Length Units
    length_units = set(u for _, u in extracted["length"])
    if len(length_units) > 1:
        issues.append("CRITICAL: Mixed length units detected. IFC4 requires strict mm or m standard.")
        
    return {
        "extracted_quantities": extracted,
        "issues": issues,
        "passed_verification": len(issues) == 0
    }

if __name__ == "__main__":
    llm_output = "The steel beam can support a load of 50 kN over a span of 4500 mm, but the secondary strut takes 200 N over 2 m."
    result = verify_physical_units(llm_output)
    print("RED-TEAM VERIFICATION RESULT:")
    print(result)
