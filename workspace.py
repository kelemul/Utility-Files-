import frappe
import json
from frappe.utils import random_string
from frappe import _

class WorkspaceManager:
    """
    A utility library to synchronize Frappe Workspace child tables 
    (Shortcuts and Links) with the modern Content JSON block architecture.
    """
    def __init__(self, workspace_name):
        self.workspace_name = workspace_name
        if not frappe.db.exists("Workspace", workspace_name):
            frappe.throw(_("Workspace {0} not found").format(workspace_name))
        
        self.doc = frappe.get_doc("Workspace", workspace_name)
        self.new_content = []

    def sync_blocks(self):
        """
        Main method to rebuild the 'content' field from child tables.
        """
        print(f"Syncing workspace: {self.workspace_name}...")

        # 1. Start with the Header block
        self.new_content = [self._create_block("header", {
            "text": self.workspace_name, 
            "level": 2
        })]

        # 2. Process Shortcuts (from tabWorkspace Shortcut)
        self._process_shortcuts()

        # 3. Process Cards (from tabWorkspace Link)
        self._process_cards()

        # 4. Finalize and Save
        self.doc.content = json.dumps(self.new_content)
        
        # We use ignore_links=True if your version allows it, 
        # otherwise we rely on cleaning the doc object manually.
        try:
            self.doc.save(ignore_permissions=True)
        except TypeError:
            # Fallback for newer versions that removed ignore_links kwarg
            self._remove_invalid_links()
            self.doc.save(ignore_permissions=True)

        frappe.db.commit()
        return f"Successfully rebuilt {self.workspace_name}."

    def _process_shortcuts(self):
        """Maps rows from the Shortcut child table to JSON blocks."""
        if hasattr(self.doc, "shortcuts") and self.doc.shortcuts:
            for sc in sorted(self.doc.shortcuts, key=lambda x: x.idx):
                # Ensure the target actually exists
                if sc.type == "DocType" and not frappe.db.exists("DocType", sc.link_to):
                    print(f"  [Skipped Shortcut] {sc.link_to} does not exist.")
                    continue

                self.new_content.append(self._create_block("shortcut", {
                    "shortcut_name": sc.label or sc.link_to,
                    "link_to": sc.link_to,
                    "type": sc.type,
                    "icon": sc.icon,
                    "color": sc.color,
                    "col": 3
                }))

    def _process_cards(self):
        """Maps Card Breaks from the Link child table to JSON blocks."""
        if hasattr(self.doc, "links") and self.doc.links:
            for link in sorted(self.doc.links, key=lambda x: x.idx):
                if link.type == "Card Break":
                    self.new_content.append(self._create_block("card", {
                        "card_name": link.label,
                        "col": 4
                    }))

    def _remove_invalid_links(self):
        """Manually purges links that fail validation to allow saving."""
        valid_links = []
        for l in self.doc.links:
            if l.link_type == "DocType" and l.link_to and not frappe.db.exists("DocType", l.link_to):
                continue
            valid_links.append(l)
        self.doc.set("links", valid_links)

    def _create_block(self, block_type, data):
        """Generates the dictionary structure for a content block."""
        return {
            "id": random_string(10),
            "type": block_type,
            "data": data
        }

# --- Library Helper Functions ---

def fix_workspace(workspace_name):
    """Fix a specific workspace."""
    wm = WorkspaceManager(workspace_name)
    return wm.sync_blocks()

def fix_all_workspaces():
    """Fixes every workspace in the system."""
    workspaces = frappe.get_all("Workspace", filters={"is_standard": 0})
    for ws in workspaces:
        try:
            fix_workspace(ws.name)
            print(f"Fixed: {ws.name}")
        except Exception as e:
            print(f"Failed to fix {ws.name}: {str(e)}")
    
    frappe.clear_cache()

if __name__ == "__main__":
    # If run as a script directly
    fix_workspace("Plantation")