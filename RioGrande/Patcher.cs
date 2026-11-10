using System;
using Effects.Decals;
using HarmonyLib;
using Model.ComponentBuilders;
using UnityEngine;

namespace RioGrande
{
    internal static class Patcher
    {
        private static Harmony _harmony;

        public static void Patch(string id)
        {
            _harmony = new Harmony(id);
            try
            {
                _harmony.PatchAll(typeof(Patcher).Assembly);
                ModEntry.Log?.Info("RioGrande: patched DecalComponentBuilder.ApplyImage.");
            }
            catch (Exception ex)
            {
                // A game update renamed something: leave the game untouched.
                _harmony.UnpatchAll(id);
                _harmony = null;
                ModEntry.Log?.Error("RioGrande: patching failed, heralds won't show: " + ex.Message);
            }
        }

        public static void Unpatch()
        {
            _harmony?.UnpatchAll(_harmony.Id);
            _harmony = null;
        }
    }

    // When a paint scheme gives an image decal one of our pictures, put it on the decal the
    // way the game's own loader would; anything else goes through the game as usual.
    [HarmonyPatch(typeof(DecalComponentBuilder), "ApplyImage")]
    internal static class ApplyImagePatch
    {
        private static readonly AccessTools.FieldRef<ImageDecalProjectorHelper, Material> HelperMaterial =
            AccessTools.FieldRefAccess<ImageDecalProjectorHelper, Material>("_material");
        private static readonly AccessTools.FieldRef<ImageDecalProjectorHelper, int> TextureProperty =
            AccessTools.FieldRefAccess<ImageDecalProjectorHelper, int>("_seedTextureProperty");
        private static readonly AccessTools.FieldRef<ImageDecalProjectorHelper, IDisposable> ImageHandle =
            AccessTools.FieldRefAccess<ImageDecalProjectorHelper, IDisposable>("_imageHandle");
        private static readonly Action<ImageDecalProjectorHelper> RecomputeFit =
            AccessTools.MethodDelegate<Action<ImageDecalProjectorHelper>>(AccessTools.Method(typeof(ImageDecalProjectorHelper), "RecomputeFit"));

        private static bool Prefix(ImageDecalProjectorHelper helper, string styleReference)
        {
            Texture2D texture = DecalImages.Find(styleReference);
            if (texture == null || helper == null)
                return true;
            Material material = HelperMaterial(helper);
            if (material == null)
                return false;
            // Drop whatever the game had loaded or was still loading for this decal.
            ImageHandle(helper).Dispose();
            material.SetTexture(TextureProperty(helper), texture);
            RecomputeFit(helper);
            return false;
        }
    }
}
