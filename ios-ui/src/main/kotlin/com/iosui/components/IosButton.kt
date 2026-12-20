package com.iosui.components

import androidx.compose.animation.core.Spring
import androidx.compose.animation.core.animateFloatAsState
import androidx.compose.animation.core.spring
import androidx.compose.foundation.background
import androidx.compose.foundation.gestures.detectTapGestures
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.alpha
import androidx.compose.ui.draw.clip
import androidx.compose.ui.draw.scale
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.unit.dp
import androidx.compose.foundation.text.BasicText
import androidx.compose.ui.input.pointer.pointerInput
import com.iosui.theme.IosTheme

@Composable
fun IosButton(
    text: String,
    onClick: () -> Unit,
    modifier: Modifier = Modifier,
    enabled: Boolean = true,
    contentPadding: PaddingValues = PaddingValues(horizontal = 20.dp, vertical = 14.dp),
) {
    var pressed by remember { mutableStateOf(false) }
    val alpha by animateFloatAsState(
        if (pressed) 0.6f else 1f, spring(stiffness = Spring.StiffnessMedium), label = "alpha",
    )
    val scale by animateFloatAsState(
        if (pressed) 0.97f else 1f, spring(dampingRatio = Spring.DampingRatioMediumBouncy), label = "scale",
    )
    Box(
        modifier
            .scale(scale)
            .alpha(if (enabled) alpha else 0.4f)
            .clip(RoundedCornerShape(14.dp))
            .background(IosTheme.colors.accent)
            .pointerInput(enabled) {
                if (enabled) detectTapGestures(
                    onPress = { pressed = true; tryAwaitRelease(); pressed = false },
                    onTap = { onClick() },
                )
            }
            .padding(contentPadding),
        contentAlignment = Alignment.Center,
    ) {
        BasicText(text, style = IosTheme.typography.headline.copy(color = Color.White))
    }
}
