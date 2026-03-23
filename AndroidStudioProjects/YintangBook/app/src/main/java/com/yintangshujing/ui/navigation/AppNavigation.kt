package com.yintangshujing.ui.navigation

import androidx.compose.runtime.Composable
import androidx.navigation.NavType
import androidx.navigation.compose.NavHost
import androidx.navigation.compose.composable
import androidx.navigation.compose.rememberNavController
import androidx.navigation.navArgument
import com.yintangshujing.model.Book
import com.yintangshujing.model.Chapter
import com.yintangshujing.ui.BookListScreen
import com.yintangshujing.ui.ChapterListScreen
import com.yintangshujing.ui.HomeScreen
import com.yintangshujing.ui.ReaderScreen
import com.yintangshujing.ui.SearchScreen

sealed class Screen(val route: String) {
    object Home : Screen("home")
    object BookList : Screen("book_list")
    object Search : Screen("search")
    object ChapterList : Screen("chapter_list/{bookId}") {
        fun createRoute(bookId: String) = "chapter_list/$bookId"
    }
    object Reader : Screen("reader/{chapterId}") {
        fun createRoute(chapterId: String) = "reader/$chapterId"
    }
}

@Composable
fun AppNavigation() {
    val navController = rememberNavController()
    
    val sampleBooks = listOf(
        Book("1", "诛仙", "萧鼎", chapterCount = 150, category = "玄幻", readProgress = 0.3f, lastReadChapter = "第十章"),
        Book("2", "斗破苍穹", "天蚕土豆", chapterCount = 300, category = "玄幻", readProgress = 0.7f, lastReadChapter = "第五十章"),
        Book("3", "雪中悍刀行", "烽火戏诸侯", chapterCount = 200, category = "武侠", readProgress = 0.1f, lastReadChapter = "第五章"),
        Book("4", "庆余年", "猫腻", chapterCount = 180, category = "历史"),
        Book("5", "择天记", "猫腻", chapterCount = 250, category = "玄幻"),
        Book("6", "凡人修仙传", "忘语", chapterCount = 400, category = "仙侠")
    )
    
    val categories = listOf("全部", "玄幻", "武侠", "历史", "仙侠", "都市")
    
    NavHost(navController = navController, startDestination = Screen.Home.route) {
        composable(Screen.Home.route) {
            HomeScreen(
                books = sampleBooks,
                categories = categories,
                onBookClick = { book ->
                    navController.navigate(Screen.ChapterList.createRoute(book.id))
                },
                onSearchClick = {
                    navController.navigate(Screen.Search.route)
                }
            )
        }
        
        composable(Screen.Search.route) {
            SearchScreen(
                onBack = { navController.popBackStack() },
                onBookClick = { book ->
                    navController.navigate(Screen.ChapterList.createRoute(book.id))
                }
            )
        }
        
        composable(Screen.BookList.route) {
            BookListScreen(
                books = sampleBooks,
                onBookClick = { book ->
                    navController.navigate(Screen.ChapterList.createRoute(book.title))
                }
            )
        }
        
        composable(Screen.ChapterList.route) { backStackEntry ->
            val bookId = backStackEntry.arguments?.getString("bookId") ?: ""
            val sampleChapters = listOf(
                Chapter("ch1", "第一章 青云山"),
                Chapter("ch2", "第二章 神秘来客"),
                Chapter("ch3", "第三章 天音寺", isLocked = true)
            )
            ChapterListScreen(
                chapters = sampleChapters,
                onChapterClick = { chapter ->
                    if (!chapter.isLocked) {
                        navController.navigate(Screen.Reader.createRoute(chapter.id))
                    }
                }
            )
        }
        
        composable(Screen.Reader.route) { backStackEntry ->
            val chapterId = backStackEntry.arguments?.getString("chapterId") ?: ""
            val sampleChapter = Chapter(chapterId, "章节标题", "这里是章节内容...\n\n这是一个关于修仙的故事，主人公将踏上他的修行之路。\n\n天地不仁，以万物为刍狗；圣人不仁，以百姓为刍狗。")
            ReaderScreen(
                chapter = sampleChapter,
                onBack = { navController.popBackStack() },
                onSettingsClick = { /* TODO: 打开设置页面 */ }
            )
        }
    }
}