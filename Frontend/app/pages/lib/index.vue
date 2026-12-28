<script setup lang="ts">
import { listArticles } from '../../data/lib/repository';

const articles = await listArticles();
const base = useRuntimeConfig().app.baseURL;
useHead({ title: 'Библиотека — Gap Research Lab', htmlAttrs: { lang: 'ru' } });
</script>
<template>
<main>
<nav class="navigation" aria-label="Основная навигация">
<a class="nav-link" :href="base">← Hub</a>
<a class="nav-link" :href="`${base}lab/`">Blueprint</a>
</nav>
<h1>Библиотека</h1>
<p class="lead">Тексты и материалы проекта.</p>
<a v-for="article in articles" :key="article.slug" class="article" :href="`${base}lib/${article.slug}/`"><h2>{{ article.title }}</h2><p>{{ article.description }}</p></a>
</main>
</template>
<style>

      :root { --paper:#f4ebd9; --ink:#3b2f2f; --soft:#6b5b4e; --line:#8b7355; --accent:#8b2e2e; }
      * { box-sizing:border-box; } body { margin:0; min-height:100vh; background:var(--paper); color:var(--ink); font-family:Georgia, serif; }
      main { max-width:900px; margin:0 auto; padding:48px 24px; } a { color:inherit; } .navigation { display:flex; gap:10px; }
      h1 { margin:28px 0 8px; font-size:36px; } .lead { margin:0 0 36px; color:var(--soft); font:16px 'Segoe UI', sans-serif; }
      .article { display:block; padding:24px; margin:14px 0; border:1px solid var(--line); border-radius:4px; text-decoration:none; transition:.2s; }
      .article:hover { border-color:var(--accent); transform:translateY(-2px); box-shadow:0 8px 20px #3b2f2f26; } .article h2 { margin:0 0 8px; font-size:23px; } .article p { margin:0; color:var(--soft); font:14px/1.55 'Segoe UI', sans-serif; }
    
.nav-link { display:inline-flex; align-items:center; font:13px 'Segoe UI', Arial, sans-serif; color:var(--ink-soft, #6b5b4e); text-decoration:none; border:1px solid var(--ink-line, #8b7355); padding:6px 12px; border-radius:3px; }
.nav-link:hover { color:var(--accent, #8b2e2e); border-color:var(--accent, #8b2e2e); }
</style>
