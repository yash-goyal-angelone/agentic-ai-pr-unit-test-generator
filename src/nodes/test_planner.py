"""
Test Planner Node.

Analyzes code changes and creates a structured test plan.
"""

import json
from typing import Any

import structlog

from ..agents.state import AgentState, PromptRecord, TestPlan, TestPlanItem, WorkflowStatus
from ..integrations.pragya_llm import PragyaLLM
from ..utils.prompts import TEST_PLANNER_PROMPT

logger = structlog.get_logger()


def build_context_for_planner(state: AgentState) -> str:
    """Build context string for the test planner LLM call."""
    context_parts = []

    # PR Information
    if state.pr_info:
        context_parts.append(f"## PR Information")
        context_parts.append(f"Title: {state.pr_info.title}")
        context_parts.append(f"Description: {state.pr_info.description}")
        context_parts.append(f"Author: {state.pr_info.author}")
        context_parts.append("")

    # Code Changes
    context_parts.append("## Code Changes")
    for change in state.code_changes:
        context_parts.append(f"\n### File: {change.file_path}")
        context_parts.append(f"Change Type: {change.change_type}")
        
        if change.functions_changed:
            context_parts.append(f"Functions Changed: {', '.join(change.functions_changed)}")
        
        if change.structs_changed:
            context_parts.append(f"Structs Changed: {', '.join(change.structs_changed)}")
        
        if change.new_content:
            # Include the new content (truncated if too long)
            content = change.new_content
            if len(content) > 5000:
                content = content[:5000] + "\n... (truncated)"
            context_parts.append(f"\n```go\n{content}\n```")
        elif change.diff_hunks:
            for hunk in change.diff_hunks[:3]:  # Limit hunks
                context_parts.append(f"\n```diff\n{hunk}\n```")

    # Existing Tests (from RAG)
    if state.rag_context and state.rag_context.existing_tests:
        context_parts.append("\n## Existing Test Patterns")
        for test in state.rag_context.existing_tests[:3]:
            context_parts.append(f"\n### {test.get('file_path', 'Unknown')}")
            content = test.get("content", "")
            if len(content) > 2000:
                content = content[:2000] + "\n... (truncated)"
            context_parts.append(f"```go\n{content}\n```")

    # Mock Patterns (from RAG)
    if state.rag_context and state.rag_context.mock_patterns:
        context_parts.append("\n## Mock Patterns Used")
        for mock in state.rag_context.mock_patterns[:2]:
            context_parts.append(f"\n### {mock.get('file_path', 'Unknown')}")
            content = mock.get("content", "")
            if len(content) > 1000:
                content = content[:1000] + "\n... (truncated)"
            context_parts.append(f"```go\n{content}\n```")

    return "\n".join(context_parts)


def repair_json_string(json_str: str) -> str:
    """
    Attempt to repair common JSON issues from LLM responses.
    
    Handles:
    - Unterminated strings
    - Missing closing braces/brackets
    - Trailing commas
    """
    # Remove any markdown code fences
    json_str = json_str.strip()
    if json_str.startswith("```"):
        json_str = json_str.split("```", 1)[1]
        if json_str.startswith("json"):
            json_str = json_str[4:].strip()
        if "```" in json_str:
            json_str = json_str.split("```")[0].strip()
    
    # Try to fix unterminated strings by adding closing quote before newline
    lines = json_str.split('\n')
    fixed_lines = []
    for line in lines:
        # Count quotes (excluding escaped quotes)
        quote_count = line.replace('\\"', '').count('"')
        # If odd number of quotes, likely unterminated
        if quote_count % 2 == 1 and not line.rstrip().endswith('"'):
            line = line.rstrip() + '"'
        fixed_lines.append(line)
    json_str = '\n'.join(fixed_lines)
    
    # Try to complete the JSON structure
    open_braces = json_str.count('{') - json_str.count('}')
    open_brackets = json_str.count('[') - json_str.count(']')
    
    # Add missing closing brackets/braces
    json_str += ']' * open_brackets
    json_str += '}' * open_braces
    
    # Remove trailing commas before closing brackets/braces
    json_str = json_str.replace(',]', ']').replace(',}', '}')
    
    return json_str


def parse_test_plan_response(response: str) -> TestPlan:
    """Parse the LLM response into a TestPlan object with robust error handling."""
    # Try to extract JSON from the response
    json_match = response
    if "```json" in response:
        start = response.find("```json") + 7
        end = response.find("```", start)
        if end == -1:  # No closing fence, take rest of content
            json_match = response[start:].strip()
        else:
            json_match = response[start:end].strip()
    elif "```" in response:
        start = response.find("```") + 3
        end = response.find("```", start)
        if end == -1:
            json_match = response[start:].strip()
        else:
            json_match = response[start:end].strip()
    
    # Try parsing with progressive fallbacks
    attempts = [
        ("original", json_match),
        ("repaired", repair_json_string(json_match)),
    ]
    
    last_error = None
    for attempt_name, json_str in attempts:
        try:
            data = json.loads(json_str)
            
            if attempt_name != "original":
                logger.info(f"json_parsed_with_{attempt_name}_version")
            
            items = []
            skipped_items = []
            
            for item_data in data.get("test_items", []):
                item = TestPlanItem(
                    function_name=item_data.get("function_name", ""),
                    file_path=item_data.get("file_path", ""),
                    test_type=item_data.get("test_type", "unit"),
                    description=item_data.get("description", ""),
                    priority=item_data.get("priority", 2),
                    edge_cases=item_data.get("edge_cases", []),
                    negative_cases=item_data.get("negative_cases", []),
                    skip_reason=item_data.get("skip_reason"),
                )
                
                if item.skip_reason:
                    skipped_items.append(item)
                else:
                    items.append(item)

            return TestPlan(
                items=sorted(items, key=lambda x: x.priority),
                skipped_items=skipped_items,
                reasoning=data.get("reasoning", ""),
            )

        except json.JSONDecodeError as e:
            last_error = e
            continue
    
    # All attempts failed
    logger.warning("failed_to_parse_test_plan_json_all_attempts", error=str(last_error), response_length=len(response))
    # Return a basic plan if parsing fails
    return TestPlan(reasoning="Failed to parse LLM response, using default plan")


def run(state: AgentState) -> AgentState:
    """
    Create a test plan for the PR changes.
    
    This node:
    1. Analyzes all code changes
    2. Determines what needs testing
    3. Identifies edge cases and negative cases
    4. Creates a prioritized test plan
    
    Args:
        state: Current agent state
        
    Returns:
        Updated state with test plan
    """
    state.current_node = "test_planner"
    state.log_event("starting")

    # Skip if no code changes
    if not state.code_changes:
        logger.warning("no_code_changes_to_plan")
        state.test_plan = TestPlan(reasoning="No code changes to test")
        return state

    try:
        from ..integrations.llm_router import get_analysis_llm
        llm = get_analysis_llm()  # Use OpenAI for planning

        # Build context for the planner
        context = build_context_for_planner(state)

        # Create the prompt - use replace() to avoid conflicts with {{}} in prompt templates
        prompt = TEST_PLANNER_PROMPT.replace("{context}", context)

        # Add comprehensive mode instructions
        system_msg = "You are an expert Go developer and test engineer."
        if state.comprehensive_mode:
            system_msg += (
                "\n\n⚠️ COMPREHENSIVE MODE ENABLED:\n"
                "- Generate 15-25 test items for complex functions\n"
                "- Break down large functions into multiple test scenarios\n"
                "- Create separate test items for EACH business flow\n"
                "- Test EVERY conditional branch\n"
                "- Include helper functions and downstream calls"
            )

        # Call LLM
        response = llm.chat(
            messages=[
                {"role": "system", "content": system_msg},
                {"role": "user", "content": prompt},
            ],
            temperature=0.3,  # Lower temperature for more deterministic planning
        )

        # Capture the prompt for later saving
        from datetime import datetime
        state.used_prompts.append(
            PromptRecord(
                stage="test_planner",
                system_message=system_msg,
                user_message=prompt,
                timestamp=datetime.utcnow().isoformat(),
                batch_info=None,
            )
        )

        # Parse response
        test_plan = parse_test_plan_response(response)

        # If no items were generated, create basic plan from changes
        if not test_plan.items:
            logger.warning("empty_test_plan_from_llm", creating_basic_plan=True)
            for change in state.code_changes:
                for func_name in change.functions_changed:
                    test_plan.items.append(
                        TestPlanItem(
                            function_name=func_name,
                            file_path=change.file_path,
                            test_type="unit",
                            description=f"Unit test for {func_name}",
                            priority=2,
                        )
                    )

        state.test_plan = test_plan

        state.log_event(
            "completed",
            {
                "test_items": len(test_plan.items),
                "skipped_items": len(test_plan.skipped_items),
            },
        )

        # Pretty print test plan summary
        print("\n" + "=" * 80)
        print("📋 TEST PLAN CREATED")
        print("=" * 80)
        print(f"\n📊 Summary:")
        print(f"   • Total test items: {len(test_plan.items)}")
        print(f"   • Skipped items: {len(test_plan.skipped_items)}")
        
        # Group by file
        files_map = {}
        for item in test_plan.items:
            if item.file_path not in files_map:
                files_map[item.file_path] = []
            files_map[item.file_path].append(item)
        
        print(f"   • Files to test: {len(files_map)}")
        print(f"\n📁 SOURCE FILES → NEW AI-GENERATED TEST FILES:")
        print("   (Creates new files, never overwrites existing tests)")
        print("-" * 60)
        for file_path, items in files_map.items():
            # Use the same function to get consistent naming
            path_parts = file_path.rsplit("/", 1)
            if len(path_parts) == 2:
                directory, filename = path_parts
                base_name = filename.replace(".go", "")
                test_path = f"{directory}/aiGeneratedUnitTests_{base_name}_test.go"
            else:
                base_name = file_path.replace(".go", "")
                test_path = f"aiGeneratedUnitTests_{base_name}_test.go"
            
            print(f"\n   📄 {file_path}")
            print(f"      ✨ {test_path}")
            print(f"      📝 Functions to test ({len(items)}):")
            for item in items:
                print(f"         • {item.function_name} [{item.test_type}]")
        
        if test_plan.skipped_items:
            print(f"\n⏭️  SKIPPED ITEMS:")
            for item in test_plan.skipped_items:
                print(f"   • {item.function_name}: {item.skip_reason}")
        
        print("\n" + "=" * 80 + "\n")

        logger.info(
            "test_plan_created",
            test_items=len(test_plan.items),
            skipped_items=len(test_plan.skipped_items),
        )

    except Exception as e:
        # Planning errors should create a basic plan, not fail
        logger.warning("test_planner_error", error=str(e))
        state.log_event("warning", {"error": str(e)})
        
        # Create basic plan from changes
        basic_items = []
        for change in state.code_changes:
            for func_name in change.functions_changed:
                basic_items.append(
                    TestPlanItem(
                        function_name=func_name,
                        file_path=change.file_path,
                        test_type="unit",
                        description=f"Unit test for {func_name}",
                        priority=2,
                    )
                )
        
        state.test_plan = TestPlan(
            items=basic_items,
            reasoning=f"Basic plan created due to error: {str(e)}",
        )

    return state

