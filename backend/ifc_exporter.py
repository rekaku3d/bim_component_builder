import ifcopenshell
import ifcopenshell.api
import trimesh

CATEGORY_TO_IFC = {
    "Mechanical Equipment": "IfcPump",
    "Electrical Equipment": "IfcElectricDistributionBoard",
    "Plumbing Fixtures": "IfcSanitaryTerminal",
    "Lighting Fixtures": "IfcLightFixture",
    "Pipe Accessories": "IfcValve",
    "Duct Accessories": "IfcDamper",
    "Generic Models": "IfcBuildingElementProxy",
}

def export_to_ifc4(stl_path: str, ifc_path: str, category: str, component_name: str):
    ifc = ifcopenshell.api.run("project.create_file", version="IFC4")
    project = ifcopenshell.api.run("root.create_entity", ifc, ifc_class="IfcProject", name="BIM_Component_Project")
    ifcopenshell.api.run("unit.assign_unit", ifc, length={"is_metric": True, "raw": "MILLIMETERS"})
    
    context = ifcopenshell.api.run("context.add_context", ifc, context_type="Model")
    body = ifcopenshell.api.run(
        "context.add_context", ifc,
        context_type="Model", context_identifier="Body", target_view="MODEL_VIEW", parent=context
    )

    site = ifcopenshell.api.run("root.create_entity", ifc, ifc_class="IfcSite", name="Site")
    building = ifcopenshell.api.run("root.create_entity", ifc, ifc_class="IfcBuilding", name="Building")
    storey = ifcopenshell.api.run("root.create_entity", ifc, ifc_class="IfcBuildingStorey", name="Level 0")

    ifcopenshell.api.run("aggregate.assign_object", ifc, relating_object=project, products=[site])
    ifcopenshell.api.run("aggregate.assign_object", ifc, relating_object=site, products=[building])
    ifcopenshell.api.run("aggregate.assign_object", ifc, relating_object=building, products=[storey])

    ifc_class = CATEGORY_TO_IFC.get(category, "IfcBuildingElementProxy")
    element = ifcopenshell.api.run("root.create_entity", ifc, ifc_class=ifc_class, name=component_name)
    ifcopenshell.api.run("spatial.assign_container", ifc, relating_structure=storey, products=[element])

    mesh = trimesh.load(stl_path)
    vertices = mesh.vertices.tolist()
    faces = mesh.faces.tolist()

    rep = ifcopenshell.api.run(
        "geometry.add_mesh_representation",
        ifc, context=body, vertices=[vertices], faces=[faces]
    )
    ifcopenshell.api.run("geometry.assign_representation", ifc, product=element, representation=rep)
    ifc.write(ifc_path)