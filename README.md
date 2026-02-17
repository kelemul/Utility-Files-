# Frappe Workspace Synchronizer

A utility library for Frappe/ERPNext that synchronizes Workspace child tables (Shortcuts and Links) with the modern Content JSON block architecture.

## Overview

This tool helps maintain consistency in Frappe Workspaces by rebuilding the `content` JSON field from existing Shortcut and Link child tables. This is useful when:
- Migrating workspaces to the new content block architecture
- Recovering corrupted workspace configurations
- Bulk updating multiple workspaces

## Features

- **WorkspaceManager Class**: Core utility for synchronizing individual workspaces
- **Automatic Header Creation**: Generates proper workspace headers
- **Shortcut Processing**: Converts shortcut child table rows to JSON blocks
- **Card Processing**: Transforms card breaks from links into content blocks
- **Error Handling**: Validates DocType references and skips invalid entries
- **Batch Operations**: Fix all custom workspaces at once

## Installation

1. Copy `workspace.py` to your Frappe application's workspace module:
   ```
   cp workspace.py your_frappe_app/workspace.py
   ```

2. Ensure the file is in the correct location within your app structure

## Usage

### Fix a Single Workspace

```bash
bench --site your_site_name execute your_app.workspace.fix_workspace --args "['Plantation']"
```

Replace:
- `your_site_name` with your Frappe site name
- `your_app` with your app module name
- `'Plantation'` with the workspace name to fix

### Fix All Custom Workspaces

```bash
bench --site your_site_name execute your_app.workspace.fix_all_workspaces
```

## API Reference

### `fix_workspace(workspace_name)`
Synchronizes a single workspace by rebuilding its content JSON from child tables.

**Parameters:**
- `workspace_name` (str): Name of the workspace to fix

**Returns:** Success message string

### `fix_all_workspaces()`
Iterates through all custom workspaces and synchronizes each one.

**Returns:** None (prints progress to console)

## Notes

- The utility skips shortcuts/links referencing non-existent DocTypes
- Custom workspaces (`is_standard=0`) are prioritized in batch operations
- Cache is cleared after batch operations for immediate changes
- Requires appropriate permissions to modify Workspace documents