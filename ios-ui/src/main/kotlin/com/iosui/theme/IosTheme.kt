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
    val footnote: TextStyle,
)

// Giá trị mặc định kiểu iOS; nếu Figma có token cùng tên thì ghi đè.
// Tên token Figma tìm theo camelCase, vd "accent", "background", "label".
private fun c(name: String, fallback: Long) = FigmaTokens.color(name, Color(fallback))

fun iosLightColors() = IosColors(
    accent = c("accent", 0xFF007AFF),
    background = c("background", 0xFFFFFFFF),
    groupedBackground = c("groupedBackground", 0xFFF2F2F7),
    label = c("label", 0xFF000000),
    secondaryLabel = c("secondaryLabel", 0x993C3C43),
    fill = c("fill", 0x33787880),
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

fun iosTypography() = IosTypography(
    largeTitle = FigmaTokens.text("largeTitle", TextStyle(fontSize = 34.sp, fontWeight = FontWeight.Bold)),
    title = FigmaTokens.text("title", TextStyle(fontSize = 22.sp, fontWeight = FontWeight.Bold)),
    headline = FigmaTokens.text("headline", TextStyle(fontSize = 17.sp, fontWeight = FontWeight.SemiBold)),
    body = FigmaTokens.text("body", TextStyle(fontSize = 17.sp, fontWeight = FontWeight.Normal)),
    footnote = FigmaTokens.text("footnote", TextStyle(fontSize = 13.sp, fontWeight = FontWeight.Normal)),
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
