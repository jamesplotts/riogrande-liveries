using System;
using System.Linq;
using HarmonyLib;
using Model;
using UnityEngine;

namespace RioGrande
{
    // The F7's engine room is lit like the outdoors, so its side grilles read grey; on the real
    // units they look black because it's dark in there. A flat black panel is hung just inside
    // each side's grille band, behind the louvre slats (which stand at 1.35 to 1.5 m out),
    // over the length the grille decals cover (tools/placements.py GRILLES).
    internal static class GrilleBacking
    {
        private const float X = 1.30f;
        private const float Bottom = 3.00f, Top = 3.72f;

        // Car identifier → the grilles' first and last z, in the car's frame.
        private static readonly (string ident, float from, float to)[] Units =
        {
            ("rr/ld-f7a", -6.95f, 3.85f),
            ("rr/ld-f7b", -6.95f, 6.95f),
        };

        private static readonly AccessTools.FieldRef<Car, Renderer[]> BodyRenderers =
            AccessTools.FieldRefAccess<Car, Renderer[]>("_bodyRenderers");
        private static readonly int BaseColor = Shader.PropertyToID("_BaseColor");
        private static readonly int ParamsBase = Shader.PropertyToID("_PaintParamsBase");

        public static void Fit(Car car)
        {
            var unit = Units.FirstOrDefault(u => u.ident == car.DefinitionInfo.Identifier);
            if (unit.ident == null)
                return;
            Renderer[] body = BodyRenderers(car) ?? new Renderer[0];
            Renderer source = body.FirstOrDefault(r => r != null && r.sharedMaterial != null && r.sharedMaterial.HasProperty(BaseColor));
            if (source == null)
                return;
            var material = new Material(source.sharedMaterial) { name = "RGW Grille Backing" };
            material.DisableKeyword("_PAINTMAP_ENABLE");
            foreach (int id in material.GetTexturePropertyNameIDs())
                material.SetTexture(id, null);
            material.SetColor(BaseColor, Color.black);
            if (material.HasProperty(ParamsBase))
                material.SetVector(ParamsBase, Vector4.zero); // not metallic, not smooth
            var go = new GameObject("RGW Grille Backing");
            go.layer = source.gameObject.layer;
            go.transform.SetParent(car.BodyTransform, false);
            go.AddComponent<MeshFilter>().sharedMesh = Panels(unit.from, unit.to);
            var renderer = go.AddComponent<MeshRenderer>();
            renderer.sharedMaterial = material;
            renderer.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
            BodyRenderers(car) = body.Concat(new Renderer[] { renderer }).ToArray();
        }

        // One panel each side, a face each way (with their own vertices, so each keeps its
        // normal), so it's black whichever way it's seen.
        private static Mesh Panels(float from, float to)
        {
            var verts = new System.Collections.Generic.List<Vector3>();
            var tris = new System.Collections.Generic.List<int>();
            foreach (float x in new[] { X, -X })
            {
                foreach (bool outward in new[] { true, false })
                {
                    int v = verts.Count;
                    verts.Add(new Vector3(x, Bottom, from));
                    verts.Add(new Vector3(x, Top, from));
                    verts.Add(new Vector3(x, Top, to));
                    verts.Add(new Vector3(x, Bottom, to));
                    bool flip = outward == (x > 0);
                    tris.AddRange(flip ? new[] { v, v + 2, v + 1, v, v + 3, v + 2 } : new[] { v, v + 1, v + 2, v, v + 2, v + 3 });
                }
            }
            var mesh = new Mesh { name = "RGW Grille Backing" };
            mesh.SetVertices(verts);
            mesh.SetTriangles(tris, 0);
            mesh.RecalculateNormals();
            mesh.RecalculateBounds();
            return mesh;
        }
    }

    [HarmonyPatch(typeof(Car), "HandleModelsLoaded")]
    internal static class GrilleBackingPatch
    {
        private static void Postfix(Car __instance)
        {
            if (__instance == null || __instance.BodyTransform == null)
                return;
            try
            {
                GrilleBacking.Fit(__instance);
            }
            catch (Exception ex)
            {
                ModEntry.Log?.Error("RioGrande: couldn't fit the grille backing to " + __instance.DisplayName + ": " + ex);
            }
        }
    }
}
