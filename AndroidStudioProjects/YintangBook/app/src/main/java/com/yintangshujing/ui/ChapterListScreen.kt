package com.yintangshujing.ui

import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.material3.*
import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import androidx.compose.ui.tooling.preview.Preview
import androidx.compose.ui.unit.dp
import com.yintangshujing.model.Chapter

@Composable
fun ChapterListScreen(
    chapters: List<Chapter>,
    onChapterClick: (Chapter) -> Unit
) {
    Surface(modifier = Modifier.fillMaxSize()) {
        LazyColumn(
            modifier = Modifier.padding(16.dp),
            verticalArrangement = Arrangement.spacedBy(8.dp)
        ) {
            items(chapters) { chapter ->
                ChapterListItem(chapter = chapter, onClick = { onChapterClick(chapter) })
            }
        }
    }
}

@Composable
fun ChapterListItem(
    chapter: Chapter,
    onClick: () -> Unit
) {
    Card(
        modifier = Modifier.fillMaxWidth(),
        onClick = onClick,
        enabled = !chapter.isLocked
    ) {
        Column(
            modifier = Modifier.padding(16.dp)
        ) {
            Text(
                text = chapter.title,
                style = MaterialTheme.typography.titleMedium,
                color = if (chapter.isLocked) MaterialTheme.colorScheme.outline 
                       else MaterialTheme.colorScheme.onSurface
            )
            if (chapter.isLocked) {
                Spacer(modifier = Modifier.height(4.dp))
                Text(
                    text = "锁定章节",
                    style = MaterialTheme.typography.labelSmall,
                    color = MaterialTheme.colorScheme.error
                )
            }
        }
    }
}

@Preview(showBackground = true)
@Composable
fun ChapterListScreenPreview() {
    val sampleChapters = listOf(
        Chapter("ch1", "第一章 青云山"),
        Chapter("ch2", "第二章 神秘来客", isLocked = true)
    )
    ChapterListScreen(
        chapters = sampleChapters,
        onChapterClick = {}
    )
}