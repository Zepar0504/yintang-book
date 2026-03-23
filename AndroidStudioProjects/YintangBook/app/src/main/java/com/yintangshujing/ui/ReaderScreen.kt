package com.yintangshujing.ui

import androidx.compose.foundation.gestures.detectHorizontalDragGestures
import androidx.compose.foundation.gestures.detectTapGestures
import androidx.compose.foundation.layout.*
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.filled.ArrowBack
import androidx.compose.material.icons.filled.Settings
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.input.pointer.pointerInput
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.tooling.preview.Preview
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.yintangshujing.model.Chapter

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun ReaderScreen(
    chapter: Chapter,
    onBack: () -> Unit,
    onSettingsClick: () -> Unit
) {
    var fontSize by remember { mutableStateOf(16.sp) }
    var currentPage by remember { mutableStateOf(0) }
    
    Scaffold(
        topBar = {
            TopAppBar(
                title = { Text(chapter.title) },
                navigationIcon = {
                    IconButton(onClick = onBack) {
                        Icon(Icons.AutoMirrored.Filled.ArrowBack, contentDescription = "返回")
                    }
                },
                actions = {
                    IconButton(onClick = onSettingsClick) {
                        Icon(Icons.Default.Settings, contentDescription = "设置")
                    }
                }
            )
        }
    ) { padding ->
        Box(
            modifier = Modifier
                .padding(padding)
                .fillMaxSize()
                .pointerInput(Unit) {
                    detectTapGestures(
                        onTap = { /* 处理点击翻页 */ },
                        onLongPress = { /* 处理长按事件 */ }
                    )
                    detectHorizontalDragGestures(
                        onHorizontalDrag = { _, _ -> },
                        onDragEnd = {
                            currentPage = maxOf(0, currentPage + 1)
                        }
                    )
                }
        ) {
            Text(
                text = chapter.content,
                fontSize = fontSize,
                modifier = Modifier
                    .padding(24.dp)
                    .fillMaxWidth(),
                textAlign = TextAlign.Justify
            )
        }
    }
}

@Preview(showBackground = true)
@Composable
fun ReaderScreenPreview() {
    ReaderScreen(
        chapter = Chapter("ch1", "第一章 青云山", "这是一个关于修仙的故事..."),
        onBack = {},
        onSettingsClick = {}
    )
}