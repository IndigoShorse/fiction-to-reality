<script setup lang="ts">

import { getArticleBySlug } from '../../data/lib/repository';
import { markdownToHtml } from '../../data/lib/markdown';

const article = await getArticleBySlug('dvoe-menya');
if (!article) throw createError({ statusCode: 404, statusMessage: 'Article not found' });
const title = article.title;
const base = useRuntimeConfig().app.baseURL.endsWith('/') ? useRuntimeConfig().app.baseURL : `${useRuntimeConfig().app.baseURL}/`;
const content = markdownToHtml(article.markdown);

useHead({ title: `${title} — Библиотека`, htmlAttrs: { lang: "ru" } });
</script>
<template><article><a class="back" :href="`${base}lib/`">← Библиотека</a><h1>{{ title }}</h1><div v-html="content" /></article></template>
<style>

      :root { --paper:#f4ebd9; --ink:#3b2f2f; --soft:#6b5b4e; --line:#8b7355; --accent:#8b2e2e; }
      * { box-sizing:border-box; } body { margin:0; min-height:100vh; background:var(--paper); color:var(--ink); font-family:Georgia, serif; }
      article { max-width:760px; margin:0 auto; padding:48px 24px 72px; } .back { color:var(--soft); font:13px 'Segoe UI', sans-serif; text-decoration:none; }
      h1 { margin:30px 0 36px; padding-bottom:18px; border-bottom:1px solid var(--line); font-size:40px; line-height:1.2; } h2 { margin:38px 0 14px; font-size:27px; } h3 { margin:28px 0 10px; font-size:21px; }
      p { margin:0 0 20px; font-size:18px; line-height:1.72; } blockquote { margin:24px 0; padding:4px 20px; border-left:3px solid var(--accent); color:var(--soft); }
      strong { color:var(--accent); } a { color:var(--accent); } @media (max-width:600px) { article { padding-top:28px; } h1 { font-size:32px; } p { font-size:17px; } }
    
</style>
