import os

def generate_dump(startpath, output_file):
    with open(output_file, 'w', encoding='utf-8') as out:
        out.write("PROJECT STRUCTURE\n")
        out.write("=================\n")
        for root, dirs, files in os.walk(startpath):
            if '.git' in root or '__pycache__' in root:
                continue
            level = root.replace(startpath, '').count(os.sep)
            indent = '|   ' * (level)
            out.write('{}{}/\n'.format(indent, os.path.basename(root)))
            subindent = '|   ' * (level + 1)
            for f in files:
                if f.endswith('.pyc') or f == 'generate_dump.py' or f == 'project_dump.txt': continue
                out.write('{}{}\n'.format(subindent, f))

        out.write("\n\nFILE CONTENTS\n")
        out.write("=================\n")
        for root, dirs, files in os.walk(startpath):
            if '.git' in root or '__pycache__' in root:
                continue
            for f in files:
                if f.endswith('.pyc') or f == 'generate_dump.py' or f == 'project_dump.txt': continue
                path = os.path.join(root, f)
                out.write(f"\n# ---------------------------------------------------------\n")
                out.write(f"# FILE: {path}\n")
                out.write(f"# ---------------------------------------------------------\n\n")
                try:
                    with open(path, 'r', encoding='utf-8') as f_obj:
                        out.write(f_obj.read())
                except Exception as e:
                    out.write(f"Error reading {path}: {e}\n")

if __name__ == "__main__":
    start_dir = "."
    generate_dump(start_dir, "project_dump.txt")
