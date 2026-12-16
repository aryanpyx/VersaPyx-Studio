# Database & Storage Architecture (`data/versapyx.db`)

## 1. Hybrid Storage Strategy
- **Structured Operational State (`SQLite 3`, `WAL` mode at `data/versapyx.db`)**: Transactional relational store for projects metadata + active selection, assets catalog, 212 skill definitions + enable/disable state, custom workflows, queued/historical jobs, execution audit logs, approvals, generated outputs, settings/preferences (DPAPI-protected secrets on Windows), and key-value caches.
- **Heavy Media & NLE Interchange Files (`projects/`, `Raw Clips/`, `inputs/`, `outputs/`, `checkpoints/`)**: Immutable original media stays on filesystem; generated timelines (`timeline.json`), `.fcproj` XML/JSONL, intermediate proxies (`previews/proxies/`), LUTs, and rendered MP4/WAV/SRT deliverables live on disk referenced by path and tracked inside `outputs` / `projects`.

## 2. Relational Schema (`ER Diagram`)

```mermaid
erDiagram
    PROJECTS ||--o{ JOBS : runs
    PROJECTS ||--o{ OUTPUTS : produces
    PROJECTS ||--o{ EXECUTION_LOGS : traces
    SKILLS ||--o{ EXECUTION_LOGS : executes
    WORKFLOWS ||--o{ EXECUTION_LOGS : runs
    JOBS ||--o{ OUTPUTS : generates

    PROJECTS {
        text id PK
        text name
        text preset_id
        text status
        text aspect_ratio
        text resolution
        int fps
        real duration_sec
        text color_preset
        text timeline_json
        text six_pass_review_json
        int is_active
        text created_at
        text updated_at
    }
    ASSETS {
        text asset_id PK
        text path UNIQUE
        text filename
        text kind
        text orientation
        int width
        int height
        real duration_sec
        real fps
        text codec
        real quality_score
        text device
        text metadata_json
        int cache_mtime_ns
        int cache_size
        text indexed_at
    }
    SKILLS {
        text skill_id PK
        text name
        text description
        text category
        text version
        text origin
        int enabled
        text input_schema_json
        text output_schema_json
        text dependencies_json
        text execution_method
        text config_options_json
        text required_permissions_json
        text resource_requirements_json
        text safety_status
        text status
        text updated_at
    }
    WORKFLOWS {
        text workflow_id PK
        text name
        text description
        text steps_json
        int is_template
        text created_at
        text updated_at
    }
    JOBS {
        text job_id PK
        text project_id FK
        text job_type
        text status
        int progress
        text message
        int cancelled
        int priority
        text payload_json
        text result_json
        text error
        text created_at
        text updated_at
    }
    EXECUTION_LOGS {
        int id PK
        text correlation_id
        text entity_type
        text entity_id
        text action
        text status
        real duration_ms
        text input_summary_json
        text output_summary_json
        text error
        text created_at
    }
    PREFERENCES {
        text key PK
        text value_json
        int is_secret
        text updated_at
    }
    OUTPUTS {
        text output_id PK
        text project_id FK
        text job_id FK
        text format
        text file_path
        int size_bytes
        real duration_sec
        text resolution
        int qa_passed
        text created_at
    }
    APPROVALS {
        text approval_id PK
        text action
        text description
        text risk_level
        text payload_json
        text status
        text created_at
        text resolved_at
    }
    CACHE_ENTRIES {
        text cache_key PK
        text namespace
        text value_json
        int mtime_ns
        int size_bytes
        text updated_at
    }
```

## 3. Startup Auto-Migration & Sync
On initialization (`init_db()`), existing `projects/*/timeline.json`, `projects/*/project.json`, `projects/_active_project.json`, `projects/production_memory.json`, and `SKILL_REGISTRY.json` seed cleanly into SQLite (`INSERT OR IGNORE` / stat-checked sync), ensuring zero regression for CLI tools and legacy workspaces.
