# Tasks: Book Content Finalization

**Input**: User request to finalize book content in /docs with 4 module files
**Prerequisites**: None (documentation-only task)
**Tests**: Not applicable (content creation)

## Format: `[ID] [P?] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- Include exact file paths in descriptions

---

## Phase 1: Content Finalization

**Purpose**: Finalize the 4 module markdown files with clean technical text

- [X] T001 [P] Update docs/module1-ros2.md with title 'ROS 2 Basics' and focus on Nodes, Topics, URDF
- [X] T002 [P] Update docs/module2-digital-twin.md with title 'Digital Twins' and focus on Gazebo, Physics, LiDAR
- [X] T003 [P] Update docs/module3-nvidia-isaac.md with title 'NVIDIA Isaac' and focus on VSLAM, Nav2
- [X] T004 [P] Update docs/module4-vla.md with title 'VLA Models' and focus on Whisper, LLM Planning
- [X] T005 Update sidebars.js to explicitly show all 4 modules in the sidebar

---

## Phase 2: Verification

**Purpose**: Ensure content is properly displayed in Docusaurus

- [X] T006 Verify all 4 modules appear in the sidebar navigation
- [X] T007 Verify all module pages render correctly in the browser

---

## Dependencies & Execution Order

### Phase Dependencies

- **Content Finalization (Phase 1)**: Tasks T001-T004 can run in parallel (different files). Task T005 can run in parallel with content tasks.
- **Verification (Phase 2)**: Depends on Phase 1 completion

### Parallel Opportunities

```bash
# All content updates can run in parallel:
Task: "Update docs/module1-ros2.md with title 'ROS 2 Basics'"
Task: "Update docs/module2-digital-twin.md with title 'Digital Twins'"
Task: "Update docs/module3-nvidia-isaac.md with title 'NVIDIA Isaac'"
Task: "Update docs/module4-vla.md with title 'VLA Models'"
Task: "Update sidebars.js to show all 4 modules"
```

---

## Implementation Strategy

### Single Pass Approach

1. Update all 4 module files in parallel (T001-T004)
2. Update sidebars.js configuration (T005)
3. Verify in browser (T006-T007)

---

## Notes

- All module files already exist and have good content - just need refinement
- Each module should focus on the specified topics (Nodes/Topics/URDF, Gazebo/Physics/LiDAR, VSLAM/Nav2, Whisper/LLM)
- Keep content technical and concise
- Ensure proper markdown formatting
- sidebars.js should explicitly list all 4 modules for clear navigation
