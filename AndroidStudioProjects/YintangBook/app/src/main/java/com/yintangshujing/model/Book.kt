package com.yintangshujing.model

data class Book(
    val id: String = "",
    val title: String,
    val author: String,
    val coverUrl: String = "",
    val chapterCount: Int = 0,
    val category: String = "玄幻",
    val description: String = "",
    val isFavorite: Boolean = false,
    val lastReadChapter: String = "",
    val readProgress: Float = 0f
)