using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using HarmonyLib;
using Model;
using RollingStock;
using UnityEngine;

namespace RioGrande
{
    // The D&RGW 39000-series stock car (built 1937), modelled from its folio diagram
    // (blender/stockcar.py). It is defined on the game's 1937 AAR 40 ft boxcar for the end
    // gear; the boxcar's own meshes are switched off and the stock car body is hung on the car
    // in their place, painted from the car's scheme by style class: "body", "roof", "frame".
    // The lettering is the car definition's own decals, which project onto this mesh.
    internal static class StockCar
    {
        public const string Identifier = "jamesplotts/rgw-stock-car";

        private static readonly Dictionary<string, (string styleClass, Color colour)> Paints =
            new Dictionary<string, (string styleClass, Color colour)>
            {
                ["paint_body"] = ("body", new Color(0.05f, 0.05f, 0.05f)),
                ["roof"] = ("roof", new Color(0.05f, 0.05f, 0.05f)),
                ["frame"] = ("frame", new Color(0.04f, 0.04f, 0.04f)),
            };

        private static readonly AccessTools.FieldRef<Car, Renderer[]> BodyRenderers =
            AccessTools.FieldRefAccess<Car, Renderer[]>("_bodyRenderers");
        private static readonly System.Reflection.PropertyInfo ComponentHostProperty =
            AccessTools.Property(typeof(Car), "ComponentHost");

        private static string _path;
        private static ObjMesh _mesh;

        public static void Load(string modDirectory)
        {
            _path = Path.Combine(modDirectory, "Models", "stockcar.obj");
        }

        public static void Fit(Car car)
        {
            if (_mesh == null)
            {
                _mesh = ObjMesh.Read(_path, "RGW Stock Car");
                ModEntry.Log?.Info($"RioGrande: loaded the stock car ({_mesh.Mesh.vertexCount} vertices).");
            }
            Renderer[] boxcar = BodyRenderers(car) ?? new Renderer[0];
            Material template = boxcar.Select(r => r.sharedMaterial).FirstOrDefault(m => m != null && m.HasProperty("_BaseColor"));
            if (template == null)
            {
                ModEntry.Log?.Error("RioGrande: no car material to start the stock car from on " + car.DisplayName);
                return;
            }
            int layer = boxcar.First(r => r.sharedMaterial == template).gameObject.layer;
            // forceRenderingOff survives the game turning the car's renderers on and off.
            foreach (Renderer r in boxcar)
                r.forceRenderingOff = true;

            var go = new GameObject("RGW Stock Car");
            go.SetActive(false);
            go.layer = layer;
            go.transform.SetParent(car.BodyTransform, false);
            go.AddComponent<MeshFilter>().sharedMesh = _mesh.Mesh;
            var materials = new Material[_mesh.Materials.Count];
            var classes = new string[materials.Length];
            for (int i = 0; i < materials.Length; i++)
            {
                var m = new Material(template) { name = "RGW Stock Car " + _mesh.Materials[i] };
                // The mesh carries no texture coordinates: plain paint, no paint map or textures.
                m.DisableKeyword("_PAINTMAP_ENABLE");
                foreach (int id in m.GetTexturePropertyNameIDs())
                    m.SetTexture(id, null);
                (string styleClass, Color colour) paint = Paints.TryGetValue(_mesh.Materials[i], out var p) ? p : ("body", Color.gray);
                m.SetColor("_BaseColor", paint.colour);
                materials[i] = m;
                classes[i] = paint.styleClass;
            }
            var renderer = go.AddComponent<MeshRenderer>();
            renderer.sharedMaterials = materials;
            if (StyleSourceOf(car) is StyleSource source)
                go.AddComponent<StylePainter>().Setup(car.DisplayName, source, renderer, classes);
            CarShaderHelper.ApplyCarLayer(new[] { renderer });
            BodyRenderers(car) = boxcar.Concat(new[] { renderer }).ToArray();
            go.SetActive(true);
        }

        private static StyleSource StyleSourceOf(Car car)
        {
            object host = ComponentHostProperty?.GetValue(car);
            return host == null ? null : AccessTools.Property(host.GetType(), "StyleSource")?.GetValue(host) as StyleSource;
        }
    }

    [HarmonyPatch(typeof(Car), "HandleModelsLoaded")]
    internal static class StockCarPatch
    {
        private static void Postfix(Car __instance)
        {
            if (__instance == null || __instance.BodyTransform == null
                || __instance.DefinitionInfo.Identifier != StockCar.Identifier)
                return;
            try
            {
                StockCar.Fit(__instance);
            }
            catch (Exception ex)
            {
                ModEntry.Log?.Error("RioGrande: couldn't fit the stock car body to " + __instance.DisplayName + ": " + ex);
            }
        }
    }
}
