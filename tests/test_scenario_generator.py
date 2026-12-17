"""Exercise the actual prompt and response handling without external services."""

from types import SimpleNamespace
from unittest.mock import Mock

from ai_test_generator.generators import scenario_generator


def test_generate_gherkin_without_external_services(tmp_path, monkeypatch):
    settings = SimpleNamespace(cache_dir=tmp_path, ai_model="mock", jira_project_key="DEMO")
    monkeypatch.setattr(scenario_generator, "get_settings", lambda: settings)
    resources = Mock()
    resources.load_gherkin_examples.return_value = ""
    resources.get_openapi_user_service_schema.return_value = {"paths": {"/users": {"post": {}}}}
    generator = scenario_generator.ScenarioGenerator(resources)
    scenario = "@TEST_DEMO-1\nScenario: @test=DEMO-1 Create user\n  Then status is 201"
    reply = SimpleNamespace(content=f"<think>draft</think>\n{scenario}")
    chat = Mock(return_value={"message": reply})
    monkeypatch.setattr(scenario_generator.ollama, "chat", chat)

    story = "Create a user account"
    assert generator.generate_gherkin(story) == scenario
    prompt = chat.call_args.kwargs["messages"][0]["content"]
    assert story in prompt
    assert "/users: POST" in prompt
    assert chat.call_args.kwargs["model"] == settings.ai_model
    assert generator.generate_gherkin(story) == scenario
    chat.assert_called_once()
