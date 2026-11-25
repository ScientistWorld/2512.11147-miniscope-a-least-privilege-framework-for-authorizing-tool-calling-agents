"""MiniScope reproduction: permission hierarchy + least-privilege ILP (Zhu et al., 2025)."""

from .hierarchy import PermissionHierarchy, build_hierarchy
from .ilp import solve_least_privilege

__all__ = ["PermissionHierarchy", "build_hierarchy", "solve_least_privilege"]
