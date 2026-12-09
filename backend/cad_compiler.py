# backend/cad_compiler.py
import os
import tempfile
import build123d as bd
from build123d import export_gltf, export_step, export_stl
from ifc_exporter import export_to_ifc4

def compile_and_export(code: str, category: str, name: str = "Component") -> dict:
    namespace = {}
    exec(code, namespace)
    
    part = namespace.get("result_part")
    if part is None:
        raise ValueError("Generated script did not assign `result_part`.")

    out_dir = tempfile.mkdtemp(prefix="bim_builder_")
    glb_path = os.path.join(out_dir, f"{name}.glb")
    step_path = os.path.join(out_dir, f"{name}.step")
    stl_path = os.path.join(out_dir, f"{name}.stl")
    ifc_path = os.path.join(out_dir, f"{name}.ifc")

    export_gltf(part, glb_path, binary=True)
    export_step(part, step_path)
    export_stl(part, stl_path)
    export_to_ifc4(stl_path, ifc_path, category, name)

    return {
        "glb": glb_path,
        "step": step_path,
        "stl": stl_path,
        "ifc": ifc_path,
    }