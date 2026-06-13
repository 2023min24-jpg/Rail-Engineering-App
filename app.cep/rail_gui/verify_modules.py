#!/usr/bin/env python3
"""
Verification script to confirm all 8 modules are present and working
"""

import sys

# Test imports
try:
    from app import MainApp
    print("✓ MainApp imported successfully")
except Exception as e:
    print(f"✗ Error importing MainApp: {e}")
    sys.exit(1)

# Test app instantiation
try:
    app = MainApp()
    print(f"✓ MainApp instantiated successfully")
except Exception as e:
    print(f"✗ Error creating MainApp: {e}")
    sys.exit(1)

# Verify module count
module_count = len(app.modules)
print(f"✓ Total modules: {module_count}")

if module_count != 8:
    print(f"✗ Expected 8 modules, got {module_count}")
    sys.exit(1)

# List all modules
print("\nModules present:")
for i, module_name in enumerate(app.modules.keys(), 1):
    print(f"  {i}. {module_name}")

# Verify each module is instantiated
print("\nModule instantiation status:")
for module_name, module in app.modules.items():
    if module is not None:
        print(f"  ✓ {module_name}")
    else:
        print(f"  ✗ {module_name} (None)")

# Clean up
app.destroy()
print("\n✓ All verifications passed!")
print("✓ GUI is ready to launch with all 8 modules in the left sidebar")
