using System;
using System.Collections.Generic;
using Effects.Decals;
using HarmonyLib;
using Model.ComponentBuilders;
using TMPro;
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
                ModEntry.Log?.Info("RioGrande: patched decal pictures and paint maps.");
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

    // The game stretches a decal's picture to fill the decal unless the scheme crops it, which
    // would squash a herald into whatever box a car has room for. Keep each herald's own
    // proportions, centred in its box; the stripes are meant to stretch the length of the car.
    [HarmonyPatch(typeof(ImageDecalProjectorHelper), "RecomputeFit")]
    internal static class RecomputeFitPatch
    {
        private static readonly int DestRect = Shader.PropertyToID("_UVDestRect");
        private static readonly AccessTools.FieldRef<ImageDecalProjectorHelper, Material> HelperMaterial =
            AccessTools.FieldRefAccess<ImageDecalProjectorHelper, Material>("_material");
        private static readonly AccessTools.FieldRef<ImageDecalProjectorHelper, int> TextureProperty =
            AccessTools.FieldRefAccess<ImageDecalProjectorHelper, int>("_seedTextureProperty");
        private static readonly Func<ImageDecalProjectorHelper, Vector3> DefinitionSize =
            AccessTools.MethodDelegate<Func<ImageDecalProjectorHelper, Vector3>>(AccessTools.PropertyGetter(typeof(ImageDecalProjectorHelper), "DefinitionSize"));

        private static void Postfix(ImageDecalProjectorHelper __instance)
        {
            Material material = HelperMaterial(__instance);
            if (material == null)
                return;
            Texture texture = material.GetTexture(TextureProperty(__instance));
            if (!DecalImages.KeepsProportions(texture))
                return;
            Vector3 size = DefinitionSize(__instance);
            if (size.x <= 0f || size.y <= 0f)
                return;
            float picture = (float)texture.width / texture.height;
            float box = size.x / size.y;
            float w = picture >= box ? 1f : picture / box;
            float h = picture >= box ? box / picture : 1f;
            material.SetVector(DestRect, new Vector4((1f - w) * 0.5f, (1f - h) * 0.5f, w, h));
        }
    }

    // Locomotive paint maps: the game's paint script hands a scheme's "image" to
    // NativeMaterial.setTexture, which (like decals) only loads from asset bundles. Serve ours.
    [HarmonyPatch]
    internal static class SetTexturePatch
    {
        private static readonly Type NativeMaterialType = AccessTools.TypeByName("Game.Scripting.Modules.Railroader.NativeMaterial");
        private static readonly Type HandlesType = AccessTools.TypeByName("Game.Scripting.Modules.Railroader.PaintAssetHandles");
        private static readonly AccessTools.FieldRef<object, Material> MaterialField = AccessTools.FieldRefAccess<Material>(NativeMaterialType, "_material");
        private static readonly AccessTools.FieldRef<object, GameObject> OwnerField = AccessTools.FieldRefAccess<GameObject>(NativeMaterialType, "_assetOwner");
        private static readonly System.Reflection.MethodInfo Begin = AccessTools.Method(HandlesType, "Begin");

        private static System.Reflection.MethodBase TargetMethod() => AccessTools.Method(NativeMaterialType, "setTexture");

        // A game paint map that one of our schemes names only to put the paint script on the path
        // that uses a map at all, served by ours instead for that scheme: the GP9 script paints its
        // frame and underbody with a map only when it is the game's Rio Grande one.
        private static readonly Dictionary<(string style, string map), string> SchemeMaps =
            new Dictionary<(string style, string map), string>
            {
                [("jamesplotts/rgw-gp9-black-orange", "./paintmap-Frame-RIO")] = "jamesplotts/rgw-gp9-frame.png",
            };
        private static readonly System.Reflection.PropertyInfo ComponentHostProperty =
            AccessTools.Property(typeof(Model.Car), "ComponentHost");

        private static string StyleOf(GameObject owner)
        {
            Model.Car car = owner != null ? owner.GetComponentInParent<Model.Car>() : null;
            object host = car != null ? ComponentHostProperty?.GetValue(car) : null;
            var source = host == null ? null : AccessTools.Property(host.GetType(), "StyleSource")?.GetValue(host) as Model.StyleSource;
            return source?.Style?.Identifier;
        }

        private static bool Prefix(object __instance, string name, ref string assetRef)
        {
            if (assetRef != null && assetRef.StartsWith("./")
                && SchemeMaps.TryGetValue((StyleOf(OwnerField(__instance)), assetRef), out string ours))
                assetRef = ours;
            Texture2D texture = DecalImages.Find(assetRef);
            if (texture == null || string.IsNullOrEmpty(name))
                return true;
            Material material = MaterialField(__instance);
            if (material == null)
                return false;
            // Cancel any game load still on its way for this property, so it can't land on top.
            GameObject owner = OwnerField(__instance);
            Component handles = owner != null ? owner.GetComponent(HandlesType) : null;
            if (handles != null)
                Begin.Invoke(handles, new object[] { name });
            material.SetTexture(Shader.PropertyToID(name), texture);
            return false;
        }
    }

    // A road number that only our schemes show: the SW1 switcher's number low on its front.
    // The car's base style blanks its text (tools/placements.py), so other schemes leave it
    // empty; a scheme that wants it sets the text to NumberMarker, which stands for the number.
    [HarmonyPatch(typeof(DecalComponentBuilder), "GetStyleText")]
    internal static class StyleTextPatch
    {
        public const string NumberClass = "rgwFrontNumber";
        public const string NumberMarker = "#roadNumber";

        private static void Postfix(RollingStock.CarStyle style, string styleClass, ref string __result)
        {
            if (styleClass == null || !styleClass.Contains(NumberClass))
                return;
            if (__result == NumberMarker)
                __result = null;  // the decal's own content: the road number
            else if (style == null)
                __result = "";
        }
    }

    // Bold and extended decal text. The game's text style has no weight or width, only a font
    // family, so a family with modifiers after it ("serif-wide", "sans-serif-bold", both) draws
    // in that family, bolded ("-bold"), or stretched sideways by Wide ("-wide"): laid out in
    // 1/Wide of the decal's width and then stretched to fill it, so the letters keep their height
    // and come out wider than they are tall.
    internal static class FontModifiers
    {
        public const float Wide = 1.6f;

        public static string Base(string family, out bool bold, out bool wide)
        {
            bold = wide = false;
            if (family == null)
                return null;
            for (bool more = true; more;)
            {
                more = false;
                if (family.EndsWith("-bold")) { bold = more = true; family = family.Substring(0, family.Length - 5); }
                if (family.EndsWith("-wide")) { wide = more = true; family = family.Substring(0, family.Length - 5); }
            }
            return family;
        }
    }

    // The style's family check knows only the game's families: let a known one with modifiers
    // through.
    [HarmonyPatch(typeof(DecalComponentBuilder), "GetStyleFontFamily")]
    internal static class FontFamilyCheckPatch
    {
        private static bool Prefix(RollingStock.CarStyle style, string styleClass, string decalId, ref string __result)
        {
            if (style == null)
                return true;
            var value = style.ResolveProperty("Decal", styleClass, decalId, "font-family");
            string family = value.IsNull ? null : value.StringValue;
            string plain = FontModifiers.Base(family, out bool bold, out bool wide);
            if (!(bold || wide) || !RollingStock.CarStyle.IsKnownFontFamily(plain))
                return true;
            __result = family;
            return false;
        }
    }

    [HarmonyPatch(typeof(CanvasDecalRenderer), "ApplyFontFamily")]
    internal static class FontModifiersPatch
    {
        private static readonly Dictionary<TMP_Text, (FontStyles style, Vector3 scale, Vector4 margin)> Defaults =
            new Dictionary<TMP_Text, (FontStyles style, Vector3 scale, Vector4 margin)>();

        private static void Prefix(TMP_Text label, ref DecalTextStyle textStyle, out (bool bold, bool wide) __state)
        {
            if (!Defaults.ContainsKey(label))
                Defaults[label] = (label.fontStyle, label.rectTransform.localScale, label.margin);
            string plain = FontModifiers.Base(textStyle.FontFamily, out bool bold, out bool wide);
            __state = (bold, wide);
            if (bold || wide)
                textStyle = new DecalTextStyle(textStyle.FontSize, plain, textStyle.TextAlign);
        }

        private static void Postfix(TMP_Text label, (bool bold, bool wide) __state)
        {
            // The renderer reuses its label for every decal, so set these each time.
            var (style, scale, margin) = Defaults[label];
            label.fontStyle = __state.bold ? style | FontStyles.Bold : style;
            label.rectTransform.localScale = scale;
            label.margin = margin;
            if (__state.wide)
            {
                // Narrow the text's room by side margins, then stretch it about the label's pivot
                // so it fills the width again: the margins split as the pivot does.
                float width = label.rectTransform.rect.width - margin.x - margin.z;
                float trim = width * (1f - 1f / FontModifiers.Wide);
                float pivot = label.rectTransform.pivot.x;
                label.margin = new Vector4(margin.x + trim * pivot, margin.y, margin.z + trim * (1f - pivot), margin.w);
                label.rectTransform.localScale = new Vector3(scale.x * FontModifiers.Wide, scale.y, scale.z);
            }
        }
    }

    // The game draws decal text at about 12 pixels to a letter's height and no more than about
    // 540 pixels across, which suits a car number but leaves a long letterboard (our passenger
    // cars' run 15-19 m) blurred and ragged. Long decals get about PerMetre pixels to the metre,
    // up to the text atlas's page width.
    [HarmonyPatch(typeof(CanvasDecalRenderer), "CalculateTextureSize")]
    internal static class LongTextResolutionPatch
    {
        private const float PerMetre = 110f;
        private const int MaxWidth = 2048;  // TextAtlas.PageSize

        private static void Postfix(Vector2 decalProjectorSize, ref (int width, int height) __result)
        {
            if (decalProjectorSize.x < 2.5f || decalProjectorSize.y <= 0f)
                return;
            int width = Mathf.Min(MaxWidth, Mathf.CeilToInt(decalProjectorSize.x * PerMetre));
            if (width <= __result.width)
                return;
            __result = (width, Mathf.Max(8, Mathf.CeilToInt(width * decalProjectorSize.y / decalProjectorSize.x)));
        }
    }
}
