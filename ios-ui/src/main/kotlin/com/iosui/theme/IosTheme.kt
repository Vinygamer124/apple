package com.iosui.theme

import androidx.compose.foundation.isSystemInDarkTheme
import androidx.compose.runtime.Composable
import androidx.compose.runtime.CompositionLocalProvider
import androidx.compose.runtime.staticCompositionLocalOf
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.TextStyle
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.sp
import com.iosui.generated.FigmaTokens

data class IosColors(
    val accent: Color,
    val background: Color,
    val groupedBackground: Color,
    val label: Color,
    val secondaryLabel: Color,
    val fill: Color,
    val separator: Color,
)

data class IosTypography(
    val largeTitle: TextStyle,
    val title: TextStyle,
    val headline: TextStyle,
    val body: TextStyle,
    val callout: TextStyle,
    val subheadline: TextStyle,
    val footnote: TextStyle,
    val caption1: TextStyle,
    val caption2: TextStyle,
)

// Giá trị mặc định kiểu iOS; nếu Figma có token cùng tên thì ghi đè.
// Tên token theo bộ kit Apple iOS 27: colorsBlue, backgroundsPrimary, labelsPrimary, bodyRegular...
private fun c(name: String, fallback: Long) = FigmaTokens.color(name, Color(fallback))

fun iosLightColors() = IosColors(
    accent = c("colorsBlue", 0xFF0088FF),
    background = c("backgroundsPrimary", 0xFFFFFFFF),
    groupedBackground = c("groupedBackground", 0xFFF2F2F7),
    label = c("labelsPrimary", 0xFF000000),
    secondaryLabel = c("secondaryLabel", 0x993C3C43),
    fill = c("fillsSecondary", 0x33787880),
    separator = c("separator", 0x4A3C3C43),
)

fun iosDarkColors() = IosColors(
    accent = c("accentDark", 0xFF0A84FF),
    background = c("backgroundDark", 0xFF000000),
    groupedBackground = c("groupedBackgroundDark", 0xFF1C1C1E),
    label = c("labelDark", 0xFFFFFFFF),
    secondaryLabel = c("secondaryLabelDark", 0x99EBEBF5),
    fill = c("fillDark", 0x5C787880),
    separator = c("separatorDark", 0x99545458),
)

private fun t(name: String, size: Int, weight: Int) =
    FigmaTokens.text(name, TextStyle(fontSize = size.sp, fontWeight = FontWeight(weight)))

fun iosTypography() = IosTypography(
    largeTitle = t("largeTitleEmphasized", 34, 700),
    title = t("title2Emphasized", 22, 700),
    headline = t("headlineRegular", 17, 590),
    body = t("bodyRegular", 17, 400),
    callout = t("calloutRegular", 16, 400),
    subheadline = t("subheadlineRegular", 15, 400),
    footnote = t("footnoteRegular", 13, 400),
    caption1 = t("caption1Regular", 12, 400),
    caption2 = t("caption2Regular", 11, 400),
)

val LocalIosColors = staticCompositionLocalOf { iosLightColors() }
val LocalIosTypography = staticCompositionLocalOf { iosTypography() }

object IosTheme {
    val colors: IosColors @Composable get() = LocalIosColors.current
    val typography: IosTypography @Composable get() = LocalIosTypography.current
}

@Composable
fun IosTheme(darkTheme: Boolean = isSystemInDarkTheme(), content: @Composable () -> Unit) {
    CompositionLocalProvider(
        LocalIosColors provides if (darkTheme) iosDarkColors() else iosLightColors(),
        LocalIosTypography provides iosTypography(),
        content = content,
    )
}
