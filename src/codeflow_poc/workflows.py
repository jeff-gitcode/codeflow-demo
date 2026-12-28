"""Read-only built-in roles/workflow assets and custom workflow copies."""

from __future__ import annotations

import json
from dataclasses import dataclass, replace
from pathlib import Path
from typing import Any

from .config import get_settings

NodeType = str
VALID_NODE_TYPES = {"start", "role", "condition", "end"}


@dataclass(frozen=True)
class RoleDefinition:
    id: str
    name: str
    short_name: str
    responsibilities: tuple[str, ...]
    inputs: tuple[str, ...] = ()
    outputs: tuple[str, ...] = ()
    gate_rules: tuple[str, ...] = ()
    engine: str = "deterministic-simulator"
    bound_tools: tuple[str, ...] = ()

    @classmethod
    def from_dict(cls, role_id: str, data: dict[str, Any]) -> "RoleDefinition":
        return cls(
            id=role_id,
            name=str(data["name"]),
            short_name=str(data["short_name"]),
            responsibilities=tuple(str(x) for x in data.get("responsibilities", ())),
            inputs=tuple(str(x) for x in data.get("inputs", ())),
            outputs=tuple(str(x) for x in data.get("outputs", ())),
            gate_rules=tuple(str(x) for x in data.get("gate_rules", ())),
            engine=str(data.get("engine", "deterministic-simulator")),
            bound_tools=tuple(str(x) for x in data.get("bound_tools", ())),
        )


@dataclass(frozen=True)
class WorkflowNode:
    id: str
    type: NodeType
    title: str
    role: str | None = None
    requires_human_confirmation: bool = False
    next_on_pass: str | None = None
    reject_to: str | None = None
    choices: tuple[str, ...] = ()
    next_by_choice: tuple[tuple[str, str], ...] = ()

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "WorkflowNode":
        mapping = data.get("next_by_choice", {})
        return cls(
            id=str(data["id"]),
            type=str(data["type"]),
            title=str(data["title"]),
            role=str(data["role"]) if data.get("role") is not None else None,
            requires_human_confirmation=bool(data.get("requires_human_confirmation", False)),
            next_on_pass=str(data["next_on_pass"]) if data.get("next_on_pass") is not None else None,
            reject_to=str(data["reject_to"]) if data.get("reject_to") is not None else None,
            choices=tuple(str(x) for x in data.get("choices", ())),
            next_by_choice=tuple((str(k), str(v)) for k, v in mapping.items()),
        )

    def branch_target(self, choice: str) -> str:
        for key, target in self.next_by_choice:
            if key == choice:
                return target
        raise KeyError(choice)


@dataclass(frozen=True)
class WorkflowDefinition:
    id: str
    name: str
    version: int
    read_only: bool
    start_node: str
    end_node: str
    nodes: tuple[WorkflowNode, ...]

    def node(self, node_id: str) -> WorkflowNode:
        for node in self.nodes:
            if node.id == node_id:
                return node
        raise KeyError(f"Unknown workflow node: {node_id}")

    def copy_as(self, new_id: str, new_name: str) -> "WorkflowDefinition":
        if not new_id.strip() or not new_name.strip():
            raise ValueError("New workflow id and name are required")
        return replace(self, id=new_id.strip(), name=new_name.strip(), version=1, read_only=False)

    def validate(self, roles: dict[str, RoleDefinition] | None = None) -> None:
        ids = [node.id for node in self.nodes]
        if len(ids) != len(set(ids)):
            raise ValueError("Duplicate workflow node id")
        by_id = {node.id: node for node in self.nodes}
        if self.start_node not in by_id or by_id[self.start_node].type != "start":
            raise ValueError("Workflow start_node must reference a start node")
        if self.end_node not in by_id or by_id[self.end_node].type != "end":
            raise ValueError("Workflow end_node must reference an end node")
        for node in self.nodes:
            if node.type not in VALID_NODE_TYPES:
                raise ValueError(f"Invalid node type {node.type!r} on {node.id}")
            if node.type == "role" and (not node.role or (roles is not None and node.role not in roles)):
                raise ValueError(f"Unknown role on node {node.id}: {node.role!r}")
            for target in (node.next_on_pass, node.reject_to):
                if target is not None and target not in by_id:
                    raise ValueError(f"Unknown target {target!r} from node {node.id}")
            if node.type == "condition":
                if not node.choices:
                    raise ValueError(f"Condition node {node.id} requires choices")
                targets = dict(node.next_by_choice)
                if set(targets) != set(node.choices):
                    raise ValueError(f"Condition node {node.id} choice targets mismatch")
                for target in targets.values():
                    if target not in by_id:
                        raise ValueError(f"Unknown branch target {target!r} from {node.id}")
            elif node.requires_human_confirmation and node.type == "role":
                if node.next_on_pass is None:
                    raise ValueError(f"Role node {node.id} missing next_on_pass")
            elif node.type == "role" and node.next_on_pass is None:
                raise ValueError(f"Role node {node.id} missing next_on_pass")

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "WorkflowDefinition":
        return cls(
            id=str(data["id"]),
            name=str(data["name"]),
            version=int(data.get("version", 1)),
            read_only=bool(data.get("read_only", True)),
            start_node=str(data["start_node"]),
            end_node=str(data["end_node"]),
            nodes=tuple(WorkflowNode.from_dict(item) for item in data["nodes"]),
        )

    @classmethod
    def from_file(cls, path: str | Path) -> "WorkflowDefinition":
        return cls.from_dict(json.loads(Path(path).read_text(encoding="utf-8")))


class WorkflowRegistry:
    def __init__(self) -> None:
        self._items: dict[str, WorkflowDefinition] = {}

    def register_builtin(self, definition: WorkflowDefinition) -> WorkflowDefinition:
        if not definition.read_only:
            raise ValueError("Built-in workflow must be read-only")
        definition.validate()
        self._items[definition.id] = definition
        return definition

    def register_custom(self, definition: WorkflowDefinition) -> WorkflowDefinition:
        if definition.read_only:
            raise ValueError("Custom workflow must be editable")
        definition.validate()
        existing = self._items.get(definition.id)
        if existing is not None and existing.read_only:
            raise PermissionError(f"Cannot overwrite read-only built-in workflow {definition.id!r}")
        self._items[definition.id] = definition
        return definition

    def copy_builtin(self, builtin_id: str, new_id: str, new_name: str) -> WorkflowDefinition:
        source = self.get(builtin_id)
        if not source.read_only:
            raise ValueError(f"{builtin_id!r} is not a read-only built-in workflow")
        copy = source.copy_as(new_id, new_name)
        self.register_custom(copy)
        return copy

    def get(self, workflow_id: str) -> WorkflowDefinition:
        try:
            return self._items[workflow_id]
        except KeyError as exc:
            raise KeyError(f"Unknown workflow: {workflow_id}") from exc

    def list(self) -> tuple[WorkflowDefinition, ...]:
        return tuple(self._items.values())


def load_roles(data_dir: str | Path | None = None) -> dict[str, RoleDefinition]:
    base = Path(data_dir) if data_dir is not None else get_settings().data_dir
    raw = json.loads((base / "roles.json").read_text(encoding="utf-8"))
    return {role_id: RoleDefinition.from_dict(role_id, data) for role_id, data in raw.items()}


def load_builtin_workflow(data_dir: str | Path | None = None) -> WorkflowDefinition:
    base = Path(data_dir) if data_dir is not None else get_settings().data_dir
    return WorkflowDefinition.from_file(base / "workflow_general_ai_team.json")
