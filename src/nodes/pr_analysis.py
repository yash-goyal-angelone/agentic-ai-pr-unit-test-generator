"""
PR Analysis Node.

Generates comprehensive analysis of generated tests using LLM.
"""

import structlog
from typing import Dict, List, Any

from ..agents.state import AgentState
from ..integrations.pragya_llm import PragyaLLM

logger = structlog.get_logger()


PR_ANALYSIS_PROMPT = """
You are a Senior Test Architect analyzing auto-generated test code.

Analyze the following test file and provide a comprehensive report.

## Test File: {file_path}

## Generated Test Code:
```go
{test_code}
```

## Original Source Functions:
{functions_tested}

## Test Execution Results:
- Total Test Functions: {total_test_funcs}
- Passed: {passed_tests}
- Failed: {failed_tests}
- Pass Rate: {pass_rate}%

---

Provide a detailed analysis in the following JSON format:

```json
{{
  "test_categories": [
    {{
      "category": "Session Validation",
      "test_count": 5,
      "tests": ["TestName1", "TestName2", ...]
    }}
  ],
  "coverage_analysis": {{
    "covered_areas": ["Authentication", "Input Validation", ...],
    "missing_areas": ["TSL scenarios", "CO orders", ...],
    "coverage_percentage_estimate": 75
  }},
  "quality_metrics": {{
    "code_quality": "High|Medium|Low",
    "test_naming": "Excellent|Good|Poor",
    "edge_cases_covered": "Comprehensive|Good|Basic",
    "error_scenarios": "Comprehensive|Good|Basic",
    "maintainability": "High|Medium|Low"
  }},
  "recommendations": [
    "Run separate requests for modifyOrderController",
    "Add TSL edge case tests",
    ...
  ],
  "production_readiness": {{
    "basic_validation": true,
    "session_management": true,
    "admin_authorization": true,
    "complete_business_logic": false,
    "all_functions_covered": false
  }}
}}
```

Be thorough and accurate. Analyze the actual test code, not just the counts.
"""


def analyze_generated_tests(state: AgentState) -> Dict[str, Any]:
    """
    Use LLM to analyze generated tests and create comprehensive report.
    
    Returns a detailed analysis dictionary.
    """
    if not state.generated_tests:
        return {
            "error": "No tests generated",
            "test_categories": [],
            "coverage_analysis": {},
            "quality_metrics": {},
            "recommendations": [],
            "production_readiness": {}
        }
    
    from ..integrations.llm_router import get_analysis_llm
    llm = get_analysis_llm()  # Use OpenAI for analysis
    
    # Get the first (and typically only) generated test file
    test = state.generated_tests[0]
    
    # Build absolute path to test file
    from pathlib import Path
    from ..config import get_settings
    settings = get_settings()
    
    # Use working_directory from state (local or cloned)
    if state.working_directory:
        repo_path = state.working_directory
    else:
        repo_path = settings.repo_path
    
    test_file_path = Path(repo_path) / test.file_path
    
    # Read the generated test code
    try:
        with open(test_file_path, 'r') as f:
            test_code = f.read()
    except Exception as e:
        logger.error("failed_to_read_test_file", error=str(e), file=str(test_file_path))
        test_code = "Could not read test file"
    
    # Get test execution results from last_test_result
    total_funcs = 0
    passed = 0
    failed = 0
    pass_rate = 0
    
    if state.last_test_result:
        # Count test functions from the generated test
        total_funcs = len(state.last_test_result.test_functions) if hasattr(state.last_test_result, 'test_functions') else 0
        
        # If we don't have test_functions, try to count from the test code
        if total_funcs == 0:
            import re
            test_funcs = re.findall(r'func (Test\w+)\(', test_code)
            total_funcs = len(test_funcs)
        
        # Determine pass/fail based on test result
        if state.last_test_result.passed:
            passed = total_funcs
            failed = 0
        else:
            # Count actual failures
            failed = len(state.last_test_result.test_failures) if hasattr(state.last_test_result, 'test_failures') else 0
            passed = total_funcs - failed
        
        pass_rate = (passed / total_funcs * 100) if total_funcs > 0 else 0
    
    # Format functions tested
    functions_tested = "\n".join(f"- {func}" for func in test.functions_tested)
    
    # Build prompt
    prompt = PR_ANALYSIS_PROMPT.replace("{file_path}", test.file_path)
    prompt = prompt.replace("{test_code}", test_code[:50000])  # Limit to 50k chars
    prompt = prompt.replace("{functions_tested}", functions_tested)
    prompt = prompt.replace("{total_test_funcs}", str(total_funcs))
    prompt = prompt.replace("{passed_tests}", str(passed))
    prompt = prompt.replace("{failed_tests}", str(failed))
    prompt = prompt.replace("{pass_rate}", f"{pass_rate:.1f}")
    
    logger.info("analyzing_tests_with_llm", file=test.file_path, total_funcs=total_funcs)
    
    try:
        # Call LLM for analysis
        response = llm.chat(
            messages=[
                {
                    "role": "system",
                    "content": "You are a Senior Test Architect providing detailed test analysis."
                },
                {"role": "user", "content": prompt}
            ],
            temperature=0.1,  # Low temperature for consistent analysis
            # No max_tokens limit - get complete analysis
        )
        
        # Extract JSON from response
        import json
        import re
        
        # Try to find JSON in the response (robust regex)
        # Matches ```json {...} ``` or just {...}
        json_match = re.search(r'(\{.*("test_categories"|"coverage_analysis").*\})', response, re.DOTALL)
        if json_match:
            json_str = json_match.group(1)
            # Clean up potential markdown leftovers
            if json_str.startswith("```json"):
                json_str = json_str[7:]
            if json_str.endswith("```"):
                json_str = json_str[:-3]
            analysis = json.loads(json_str)
        else:
            # Try to parse the whole response as JSON
            analysis = json.loads(response)
        
        logger.info("test_analysis_completed", categories=len(analysis.get("test_categories", [])))
        return analysis
        
    except Exception as e:
        logger.error("test_analysis_failed", error=str(e))
        return {
            "error": f"Analysis failed: {str(e)}",
            "test_categories": [],
            "coverage_analysis": {},
            "quality_metrics": {},
            "recommendations": [],
            "production_readiness": {}
        }


def format_analysis_as_markdown(analysis: Dict[str, Any], state: AgentState) -> str:
    """
    Format the analysis dictionary as a beautiful markdown report.
    """
    if "error" in analysis and analysis["error"]:
        return f"⚠️ **Analysis Error:** {analysis['error']}\n\n"
    
    # Get basic stats
    test = state.generated_tests[0] if state.generated_tests else None
    
    # Get test stats from last_test_result
    total_funcs = 0
    passed = 0
    pass_rate = 0
    
    if state.last_test_result:
        total_funcs = len(state.last_test_result.test_functions) if hasattr(state.last_test_result, 'test_functions') else 0
        
        # If we don't have test_functions count, try to extract from test code
        if total_funcs == 0 and test:
            try:
                from pathlib import Path
                from ..config import get_settings
                settings = get_settings()
                repo_path = state.working_directory if state.working_directory else settings.repo_path
                test_file_path = Path(repo_path) / test.file_path
                with open(test_file_path, 'r') as f:
                    import re
                    test_code = f.read()
                    test_funcs = re.findall(r'func (Test\w+)\(', test_code)
                    total_funcs = len(test_funcs)
            except:
                pass
        
        if state.last_test_result.passed:
            passed = total_funcs
        else:
            failed = len(state.last_test_result.test_failures) if hasattr(state.last_test_result, 'test_failures') else 0
            passed = total_funcs - failed
        
        pass_rate = (passed / total_funcs * 100) if total_funcs > 0 else 0
    
    # Count test code size
    code_size = 0
    if test:
        try:
            from pathlib import Path
            from ..config import get_settings
            settings = get_settings()
            repo_path = state.working_directory if state.working_directory else settings.repo_path
            test_file_path = Path(repo_path) / test.file_path
            with open(test_file_path, 'r') as f:
                code_size = len(f.read())
        except:
            pass
    
    md = []
    
    # Header
    md.append("# 🎉 **COMPREHENSIVE TEST ANALYSIS**\n")
    md.append("## 🏆 **Final Statistics**\n")
    md.append("| Metric | Value |")
    md.append("|--------|-------|")
    md.append(f"| **Test Functions** | **{total_funcs}** |")
    md.append(f"| **Code Size** | **{code_size:,} chars** |")
    md.append(f"| **Pass Rate** | **{pass_rate:.0f}%** ({passed}/{total_funcs}) |")
    
    if analysis.get("coverage_analysis", {}).get("coverage_percentage_estimate"):
        coverage = analysis["coverage_analysis"]["coverage_percentage_estimate"]
        md.append(f"| **Estimated Coverage** | **{coverage}%** |")
    
    md.append("")
    
    # Test Categories
    if analysis.get("test_categories"):
        md.append("## 📝 **Generated Test Functions by Category**\n")
        
        for cat in analysis["test_categories"]:
            md.append(f"### **{cat['category']} ({cat['test_count']} tests)**\n")
            for i, test_name in enumerate(cat.get("tests", []), 1):
                md.append(f"{i}. `{test_name}`")
            md.append("")
    
    # Coverage Analysis
    if analysis.get("coverage_analysis"):
        cov = analysis["coverage_analysis"]
        md.append("## 📈 **Coverage Analysis**\n")
        
        if cov.get("covered_areas"):
            md.append("### **What's Covered:**\n")
            for area in cov["covered_areas"]:
                md.append(f"- ✅ **{area}**")
            md.append("")
        
        if cov.get("missing_areas"):
            md.append("### **What's Still Missing:**\n")
            for area in cov["missing_areas"]:
                md.append(f"- ❌ {area}")
            md.append("")
    
    # Quality Metrics
    if analysis.get("quality_metrics"):
        qm = analysis["quality_metrics"]
        md.append("## 🎯 **Quality Metrics**\n")
        md.append(f"- **Code Quality:** {qm.get('code_quality', 'N/A')}")
        md.append(f"- **Test Naming:** {qm.get('test_naming', 'N/A')}")
        md.append(f"- **Edge Cases:** {qm.get('edge_cases_covered', 'N/A')}")
        md.append(f"- **Error Scenarios:** {qm.get('error_scenarios', 'N/A')}")
        md.append(f"- **Maintainability:** {qm.get('maintainability', 'N/A')}")
        md.append("")
    
    # Recommendations
    if analysis.get("recommendations"):
        md.append("## 💡 **Recommendations**\n")
        md.append("### **For Complete Coverage, Consider:**\n")
        for i, rec in enumerate(analysis["recommendations"], 1):
            md.append(f"{i}. {rec}")
        md.append("")
    
    # Production Readiness
    if analysis.get("production_readiness"):
        pr = analysis["production_readiness"]
        md.append("## ✅ **Production Readiness Assessment**\n")
        md.append("| Area | Status |")
        md.append("|------|--------|")
        for key, value in pr.items():
            status = "✅ Yes" if value else "❌ No" if value is False else "⚠️ Partial"
            readable_key = key.replace("_", " ").title()
            md.append(f"| {readable_key} | {status} |")
        md.append("")
    
    # Footer
    md.append("---")
    md.append("*This analysis was automatically generated by the Auto Test Generator AI.*")
    
    return "\n".join(md)
