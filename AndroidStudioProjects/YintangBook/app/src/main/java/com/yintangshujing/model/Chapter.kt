package com.yintangshujing.model

data class Chapter(
    val id: String,
    val title: String,
    val content: String = "本章节内容加载中...",
    val isLocked: Boolean = false
)