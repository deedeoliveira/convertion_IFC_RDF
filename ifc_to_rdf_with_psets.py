
import sys
import ifcopenshell
from rdflib import Graph, Namespace, URIRef, Literal, RDF

def ifc_guid_uri(guid):
    return URIRef(f"http://example.org/ifc#{guid}")

def prop_uri_from_name(pset_guid, prop_name):
    return URIRef(f"http://example.org/ifc#{pset_guid}_{prop_name.replace(' ', '_')}")

def main(ifc_path, output_path):
    model = ifcopenshell.open(ifc_path)
    g = Graph()
    IFC = Namespace("http://example.org/ifc#")
    g.bind("ifc", IFC)

    for space in model.by_type("IfcSpace"):
        guid = space.GlobalId
        name = getattr(space, "Name", None)
        space_uri = ifc_guid_uri(guid)
        g.add((space_uri, RDF.type, IFC["IfcSpace"]))
        g.add((space_uri, IFC["globalId"], Literal(guid)))
        if name:
            g.add((space_uri, IFC["name"], Literal(name)))

        for rel in model.by_type("IfcRelDefinesByProperties"):
            if space in rel.RelatedObjects:
                pset = rel.RelatingPropertyDefinition
                if pset.is_a("IfcPropertySet"):
                    pset_uri = ifc_guid_uri(pset.GlobalId)
                    g.add((space_uri, IFC["hasPropertySet"], pset_uri))
                    g.add((pset_uri, RDF.type, IFC["IfcPropertySet"]))
                    g.add((pset_uri, IFC["name"], Literal(pset.Name)))

                    for prop in pset.HasProperties:
                        prop_name = getattr(prop, "Name", None)
                        prop_val = getattr(prop, "NominalValue", None)
                        if prop_name:
                            prop_uri = prop_uri_from_name(pset.GlobalId, prop_name)
                            g.add((pset_uri, IFC["hasProperty"], prop_uri))
                            g.add((prop_uri, RDF.type, IFC[prop.is_a()]))
                            g.add((prop_uri, IFC["name"], Literal(prop_name)))
                            if prop_val is not None:
                                value = prop_val.wrappedValue
                                value_type = type(prop_val).__name__
                                g.add((prop_uri, IFC["nominalValue"], Literal(str(value))))
                                g.add((prop_uri, IFC["valueType"], Literal(value_type)))

    g.serialize(destination=output_path, format="turtle")
    print(f"RDF written to {output_path}")

if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("Usage: python ifc_to_rdf_with_psets.py <input.ifc> <output.ttl>")
    else:
        main(sys.argv[1], "ibs_with_psets.ttl")
