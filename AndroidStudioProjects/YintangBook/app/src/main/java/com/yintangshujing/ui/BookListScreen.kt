package com.yintangshujing.ui

import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.material3.*
import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import androidx.compose.ui.tooling.preview.Preview
import androidx.compose.ui.unit.dp
import com.yintangshujing.model.Book

@Composable
fun BookListScreen(
    books: List<Book>,
    onBookClick: (Book) -> Unit
) {
    Surface(modifier = Modifier.fillMaxSize()) {
        LazyColumn(
            modifier = Modifier.padding(16.dp),
            verticalArrangement = Arrangement.spacedBy(8.dp)
        ) {
            items(books) { book ->
                BookListItem(book = book, onClick = { onBookClick(book) })
            }
        }
    }
}

@Composable
fun BookListItem(
    book: Book,
    onClick: () -> Unit
) {
    Card(
        modifier = Modifier.fillMaxWidth(),
        onClick = onClick
    ) {
        Column(
            modifier = Modifier.padding(16.dp)
        ) {
            Text(
                text = book.title,
                style = MaterialTheme.typography.titleMedium
            )
            Spacer(modifier = Modifier.height(4.dp))
            Text(
                text = book.author,
                style = MaterialTheme.typography.bodyMedium
            )
        }
    }
}

@Preview(showBackground = true)
@Composable
fun BookListScreenPreview() {
    val sampleBooks = listOf(
        Book("1", "诛仙", "萧鼎"),
        Book("2", "斗破苍穹", "天蚕土豆"),
        Book("3", "雪中悍刀行", "烽火戏诸侯")
    )
    BookListScreen(
        books = sampleBooks,
        onBookClick = {}
    )
}