/* 首页实景回放：hero 图片区直接由 game.supuzz.cn/play 的 ?watch= 播放页占位——
   回放页自己显示社区分享封面 + 播放键，用户点它的播放键就开始播（iframe 可交互）。
   漫画图只在 iframe 加载完成前做占位，就绪后淡出。
   网站本身不含任何游戏代码，只是加载最新线上游戏的播放功能。 */
(function(){
  'use strict';
  var WATCH_ID='cmyddvnly00antj01gl1kiice';
  var frames=document.querySelectorAll('.photo-frame[data-watch]');
  if(!frames.length)return;
  function activate(frame){
    if(frame.querySelector('iframe.hero-live'))return;
    var lang=frame.getAttribute('data-watch-lang')||'en';
    var iframe=document.createElement('iframe');
    iframe.className='hero-live';
    iframe.title='SUPUZZ Garden live replay';
    iframe.setAttribute('allow','autoplay');
    var isLocalDev=/^(localhost|127\.0\.0\.1)$/.test(window.location.hostname);
    iframe.src=(isLocalDev?'http://127.0.0.1:8080':'https://game.supuzz.cn')+'/play/?watch='
      +encodeURIComponent(WATCH_ID)+'&lang='+encodeURIComponent(lang);
    iframe.addEventListener('load',function(){frame.classList.add('is-live');});
    frame.appendChild(iframe);
  }
  if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',start);else start();
  function start(){
    Array.prototype.forEach.call(frames,activate);
  }
})();
