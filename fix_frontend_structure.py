import os
import shutil

def fix_frontend_structure():
    # Define paths
    root_dir = os.path.dirname(os.path.abspath(__file__))
    frontend_src = os.path.join(root_dir, "frontend", "src")
    
    # Directories to ensure exist
    target_dirs = {
        "context": os.path.join(frontend_src, "context"),
        "components": os.path.join(frontend_src, "components"),
        "pages": os.path.join(frontend_src, "pages"),
    }
    
    for d in target_dirs.values():
        os.makedirs(d, exist_ok=True)

    # Files to move: (filename, destination_key)
    files_to_move = [
        ("AuthContext.jsx", "context"),
        ("ProtectedRoute.jsx", "components"),
        ("Login.jsx", "pages"),
        ("Dashboard.jsx", "pages"),
    ]

    print("🔧 Organizing Frontend Files...")

    for filename, dest_key in files_to_move:
        # Check if file exists in src root
        src_path = os.path.join(frontend_src, filename)
        dest_path = os.path.join(target_dirs[dest_key], filename)
        
        # Also check project root for Dashboard.jsx if it was created there
        root_path = os.path.join(root_dir, filename)

        if os.path.exists(src_path):
            shutil.move(src_path, dest_path)
            print(f"✅ Moved {filename} to src/{dest_key}/")
        elif os.path.exists(root_path):
            shutil.move(root_path, dest_path)
            print(f"✅ Moved {filename} (from root) to src/{dest_key}/")
        elif os.path.exists(dest_path):
            print(f"ℹ️  {filename} is already in src/{dest_key}/")
        else:
            print(f"⚠️  Could not find {filename} to move.")

    print("🎉 Frontend structure fixed! Vite should reload automatically.")

if __name__ == "__main__":
    fix_frontend_structure()