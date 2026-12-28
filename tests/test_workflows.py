"""Tests for role/workflow assets and read-only registry behavior."""

from __future__ import annotations

from dataclasses import replace

import pytest

from codeflow_poc.workflows import (
    WorkflowRegistry,
    load_builtin_workflow,
    load_roles,
)


def test_roles_catalog_has_five_deterministic_roles() -> None:
    roles = load_roles()
    assert set(roles) == {
        "product_manager",
        "tech_expert",
        "review_expert",
        "e2e_expert",
        "delivery_expert",
    }
    assert all(role.engine == "deterministic-simulator" for role in roles.values())
    assert all(role.responsibilities for role in roles.values())


def test_builtin_workflow_validates_roles_and_nodes() -> None:
    roles = load_roles()
    workflow = load_builtin_workflow()
    workflow.validate(roles)
    assert workflow.id == "general_ai_team"
    assert workflow.read_only is True
    assert len(workflow.nodes) == 8
    role_nodes = [node for node in workflow.nodes if node.type == "role"]
    assert [node.id for node in role_nodes] == [
        "requirement_analysis",
        "development",
        "code_review",
        "integration_test",
        "delivery_closure",
    ]
    condition = workflow.node("git_commit_authorization")
    assert condition.type == "condition"
    assert condition.choices == ("authorize_commit", "verify_only")


def test_workflow_registry_copy_and_read_only_protection() -> None:
    registry = WorkflowRegistry()
    builtin = load_builtin_workflow()
    registry.register_builtin(builtin)
    copy = registry.copy_builtin("general_ai_team", "custom_flow", "Custom Flow")
    assert copy.id == "custom_flow"
    assert copy.read_only is False
    assert len(copy.nodes) == len(builtin.nodes)
    with pytest.raises(PermissionError, match="read-only built-in"):
        registry.register_custom(copy.copy_as("general_ai_team", "Overwrite"))


def test_copy_requires_name_and_id() -> None:
    builtin = load_builtin_workflow()
    with pytest.raises(ValueError, match="required"):
        builtin.copy_as("", "Name")


def test_workflow_validation_rejects_unknown_target() -> None:
    workflow = load_builtin_workflow()
    bad_nodes = list(workflow.nodes)
    idx = next(i for i, n in enumerate(bad_nodes) if n.id == "start")
    bad_nodes[idx] = replace(bad_nodes[idx], next_on_pass="missing_node")
    bad = replace(workflow, nodes=tuple(bad_nodes))
    with pytest.raises(ValueError, match="Unknown target"):
        bad.validate(load_roles())
