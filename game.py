import streamlit as st
import streamlit.components.v1 as components

# --- 页面配置 ---
st.set_page_config(
    page_title="霓虹防御 (手机优化版)",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# CSS 注入：移除边距，强制全屏背景
st.markdown("""
    <style>
        #MainMenu {visibility: hidden;}
        footer {visibility: hidden;}
        .block-container {
            padding: 0 !important;
            margin: 0 !important;
            overflow: hidden;
        }
        iframe {
            position: fixed;
            top: 0;
            left: 0;
            width: 100vw;
            height: 100vh;
            border: none;
            z-index: 9999;
        }
    </style>
""", unsafe_allow_html=True)

# --- 核心游戏引擎 (HTML/JS) ---
game_html = """
<!DOCTYPE html>
<html>
<head>
    <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no">
    <style>
        body { margin: 0; background-color: #111; overflow: hidden; touch-action: none; font-family: 'Courier New', sans-serif; }
        
        /* 游戏容器 */
        #game-container {
            position: relative;
            width: 100%;
            height: 100vh;
            max-width: 600px;
            margin: 0 auto;
            background: #000;
            overflow: hidden;
            box-shadow: 0 0 50px rgba(0,0,0,0.8);
        }

        canvas { display: block; width: 100%; height: 100%; background: radial-gradient(circle, #1a0033 0%, #000 100%); }
        
        /* UI */
        #ui { 
            position: absolute; top: 0; left: 0; width: 100%; 
            padding-top: 20px;
            text-align: center; pointer-events: none; z-index: 50; 
            background: linear-gradient(to bottom, rgba(0,0,0,0.8), rgba(0,0,0,0));
            height: 100px;
        }
        
        #scoreBoard { font-size: 28px; color: #fff; text-shadow: 0 0 10px #0ff; font-weight: bold; margin-bottom: 5px; }
        
        #hpContainer {
            width: 70%; height: 15px; background: #333; margin: 0 auto; 
            border: 2px solid #fff; border-radius: 10px; overflow: hidden; 
            box-shadow: 0 0 10px rgba(255, 0, 0, 0.5);
        }
        #hpBar { width: 100%; height: 100%; background: #0f0; transition: width 0.2s, background 0.3s; }
        #hpText { font-size: 14px; color: #ddd; margin-top: 2px; font-weight: bold; }
        #statusText { height: 30px; font-size: 20px; font-weight: bold; color: #fff; text-shadow: 0 0 10px #fff; margin-top: 10px; }

        /* Game Over */
        #gameOver { display: none; position: absolute; top: 40%; left: 50%; transform: translate(-50%, -50%); text-align: center; background: rgba(0,0,0,0.95); padding: 30px; border: 3px solid #f00; border-radius: 15px; z-index: 100; color: white; width: 80%; box-shadow: 0 0 50px #f00; }
        button.restart-btn { background: linear-gradient(45deg, #f00, #a00); color: white; border: none; padding: 15px 40px; font-size: 22px; border-radius: 8px; margin-top: 20px; font-weight: bold; cursor: pointer; }

        /* Controls */
        .control-zone { position: absolute; bottom: 40px; z-index: 60; display: flex; gap: 10px; }
        #dpad { left: 20px; }
        #action { right: 20px; }

        .btn { 
            width: 65px; height: 65px; 
            background: rgba(255, 255, 255, 0.15); 
            border: 2px solid rgba(255, 255, 255, 0.3); 
            border-radius: 50%; 
            color: rgba(255,255,255,0.8); font-size: 24px; 
            display: flex; align-items: center; justify-content: center;
            user-select: none; -webkit-user-select: none;
            touch-action: none;
            cursor: pointer;
        }
        .btn:active { background: rgba(0, 255, 255, 0.5); border-color: #0ff; transform: scale(0.95); }
        
        .dpad-row { display: flex; justify-content: center; width: 100%; }
        #dpad-grid { display: flex; flex-direction: column; align-items: center; gap: 8px; }
        
        #shootBtn { 
            width: 90px; height: 90px; 
            background: rgba(255, 0, 0, 0.2); 
            border-color: rgba(255, 50, 50, 0.5); 
            font-size: 30px; 
        }
        #shootBtn:active { background: rgba(255, 0, 0, 0.6); border-color: #f00; transform: scale(0.95); }

        /* 横屏警告 */
        #landscape-warning {
            display: none;
            position: fixed; top: 0; left: 0; width: 100%; height: 100%;
            background: #000; z-index: 99999;
            color: #0ff; flex-direction: column; justify-content: center; align-items: center; text-align: center;
        }
        .rotate-icon { font-size: 50px; margin-bottom: 20px; animation: rotate 2s infinite; }
        @keyframes rotate { 0% { transform: rotate(0deg); } 25% { transform: rotate(-90deg); } 100% { transform: rotate(-90deg); } }

        @media screen and (orientation: landscape) and (max-height: 600px) {
            #landscape-warning { display: flex; }
            #game-container { display: none; }
        }

    </style>
</head>
<body>

    <div id="landscape-warning">
        <div class="rotate-icon">📱</div>
        <h1>请旋转手机</h1>
        <p>竖屏游玩体验更佳</p>
    </div>

    <div id="game-container">
        <div id="ui">
            <div id="scoreBoard">SCORE: 0</div>
            <div id="hpContainer"><div id="hpBar"></div></div>
            <div id="hpText">HP: 100%</div>
            <div id="statusText"></div>
        </div>

        <div id="gameOver">
            <h1 style="color: #f33; margin: 0 0 10px 0;">MISSION FAILED</h1>
            <p id="finalScore" style="font-size: 18px; color: #ccc;">Score: 0</p>
            <button class="restart-btn" onclick="resetGame()">RETRY</button>
        </div>

        <div id="dpad" class="control-zone">
            <div id="dpad-grid">
                <div class="dpad-row"><div class="btn" id="btnUp">▲</div></div>
                <div class="dpad-row">
                    <div class="btn" id="btnLeft" style="margin-right: 15px;">◀</div>
                    <div class="btn" id="btnRight" style="margin-left: 15px;">▶</div>
                </div>
                <div class="dpad-row"><div class="btn" id="btnDown">▼</div></div>
            </div>
        </div>

        <div id="action" class="control-zone">
            <div class="btn" id="shootBtn">🔥</div>
        </div>

        <canvas id="gameCanvas"></canvas>
    </div>

    <script>
        const canvas = document.getElementById('gameCanvas');
        const ctx = canvas.getContext('2d');
        const container = document.getElementById('game-container');
        
        function resize() {
            canvas.width = container.clientWidth;
            canvas.height = container.clientHeight;
        }
        window.addEventListener('resize', resize);
        resize();

        let gameRunning = true;
        let score = 0;
        let freezeTimer = 0;
        
        const keys = { ArrowUp: false, ArrowDown: false, ArrowLeft: false, ArrowRight: false, " ": false };

        function bindTouch(id, keyName) {
            const btn = document.getElementById(id);
            const start = (e) => { e.preventDefault(); keys[keyName] = true; };
            const end = (e) => { e.preventDefault(); keys[keyName] = false; };
            btn.addEventListener('touchstart', start, {passive: false});
            btn.addEventListener('touchend', end, {passive: false});
            btn.addEventListener('mousedown', start);
            btn.addEventListener('mouseup', end);
        }

        bindTouch('btnUp', 'ArrowUp');
        bindTouch('btnDown', 'ArrowDown');
        bindTouch('btnLeft', 'ArrowLeft');
        bindTouch('btnRight', 'ArrowRight');
        bindTouch('shootBtn', ' ');

        window.addEventListener('keydown', (e) => {
            if(["ArrowUp","ArrowDown","ArrowLeft","ArrowRight"," "].includes(e.key)) {
                e.preventDefault();
                keys[e.key] = true;
            }
        });
        window.addEventListener('keyup', (e) => {
            if(keys.hasOwnProperty(e.key)) keys[e.key] = false;
        });

        class Player {
            constructor() {
                this.w = 40; this.h = 40;
                this.x = canvas.width / 2 - this.w / 2;
                this.y = canvas.height - 200; 
                this.baseSpeed = 6; // 【修改点1】玩家速度提升，操作更跟手
                this.speed = this.baseSpeed; 
                this.color = '#00ffff'; 
                this.bullets = [];
                this.shootTimer = 0;
                this.maxHp = 100;
                this.hp = 100;
                this.buffTimer = 0;
                this.buffType = null;
            }

            update() {
                if (keys.ArrowUp && this.y > 0) this.y -= this.speed;
                if (keys.ArrowDown && this.y < canvas.height - this.h) this.y += this.speed;
                if (keys.ArrowLeft && this.x > 0) this.x -= this.speed;
                if (keys.ArrowRight && this.x < canvas.width - this.w) this.x += this.speed;

                if (keys[" "]) {
                    if (this.shootTimer === 0) {
                        this.fire();
                        this.shootTimer = 8;
                    }
                }
                if (this.shootTimer > 0) this.shootTimer--;

                if (this.buffTimer > 0) {
                    this.buffTimer--;
                    if (this.buffTimer === 0) {
                        this.speed = this.baseSpeed;
                        this.buffType = null;
                        this.color = '#00ffff';
                        document.getElementById('statusText').innerText = "";
                    }
                }
            }

            fire() {
                if (this.buffType === 'MULTI') {
                    this.bullets.push(new Bullet(this.x + this.w/2, this.y, 0));
                    this.bullets.push(new Bullet(this.x + this.w/2, this.y, -4));
                    this.bullets.push(new Bullet(this.x + this.w/2, this.y, 4));
                } else {
                    this.bullets.push(new Bullet(this.x + this.w/2, this.y, 0));
                }
            }

            takeDamage(amount) {
                this.hp -= amount;
                updateHpUI();
                const ui = document.getElementById('ui');
                ui.style.backgroundColor = 'rgba(255,0,0,0.3)';
                setTimeout(() => ui.style.backgroundColor = 'rgba(0,0,0,0)', 100);
                if (this.hp <= 0) endGame();
            }

            activateBuff(type) {
                const statusEl = document.getElementById('statusText');
                if (type === 'HEAL') {
                    this.hp = Math.min(this.hp + 30, this.maxHp);
                    updateHpUI();
                    statusEl.style.color = '#ff3333';
                    statusEl.innerText = "❤️ 恢复生命";
                    setTimeout(() => statusEl.innerText = "", 1500);
                    return;
                }
                if (type === 'FREEZE') {
                    freezeTimer = 300; 
                    statusEl.style.color = '#00ffff';
                    statusEl.innerText = "❄️ 时空冻结";
                    return;
                }
                this.buffType = type;
                this.buffTimer = 600;
                if (type === 'SPEED') {
                    this.speed = 10; this.color = '#ffff00';
                    statusEl.style.color = '#ffff00'; statusEl.innerText = "⚡ 急速模式";
                } else if (type === 'MULTI') {
                    this.color = '#00ff00';
                    statusEl.style.color = '#00ff00'; statusEl.innerText = "🔫 散射模式";
                }
            }

            draw() {
                ctx.shadowBlur = 15; ctx.shadowColor = this.color; ctx.fillStyle = this.color;
                ctx.beginPath(); ctx.moveTo(this.x+this.w/2, this.y); ctx.lineTo(this.x+this.w, this.y+this.h); 
                ctx.lineTo(this.x+this.w/2, this.y+this.h-10); ctx.lineTo(this.x, this.y+this.h); ctx.closePath(); ctx.fill(); ctx.shadowBlur = 0;
                if (this.buffType) { ctx.strokeStyle = 'white'; ctx.lineWidth = 2; ctx.beginPath(); ctx.arc(this.x+this.w/2, this.y+this.h/2, 35, 0, Math.PI*2); ctx.stroke(); }
            }
        }

        class Bullet {
            constructor(x, y, vx) {
                this.x = x; this.y = y; this.vx = vx; this.r = 5; this.speed = 15; this.markedForDeletion = false;
            }
            update() { this.y -= this.speed; this.x += this.vx; if (this.y < 0) this.markedForDeletion = true; }
            draw() { ctx.fillStyle = '#ffcc00'; ctx.beginPath(); ctx.arc(this.x, this.y, this.r, 0, Math.PI * 2); ctx.fill(); }
        }

        class Enemy {
            constructor() {
                this.isSpecial = Math.random() < 0.15;
                this.w = this.isSpecial ? 35 : Math.random() * 20 + 25; this.h = this.w;
                this.x = Math.random() * (canvas.width - this.w); this.y = -50;
                
                // 【修改点2】大幅降低敌人下落速度
                // 原来: Math.random() * 2 + 2 + (score / 1500)
                // 现在: Math.random() * 1.5 + 1.2 + (score / 3000)
                this.speed = Math.random() * 1.5 + 1.2 + (score / 3000);
                
                this.color = this.isSpecial ? '#FFD700' : '#ff00ff';
                this.scoreVal = this.isSpecial ? 50 : 10;
                this.hp = this.isSpecial ? 3 : 1;
                this.markedForDeletion = false;
            }
            update() {
                if (freezeTimer > 0) return;
                this.y += this.speed;
                if (this.y > canvas.height) { this.markedForDeletion = true; player.takeDamage(10); }
            }
            draw() {
                ctx.shadowBlur = 10; ctx.shadowColor = this.color; ctx.fillStyle = freezeTimer > 0 ? '#00ffff' : this.color;
                ctx.fillRect(this.x, this.y, this.w, this.h);
                if (this.isSpecial) { ctx.strokeStyle = '#fff'; ctx.lineWidth = 2; ctx.strokeRect(this.x, this.y, this.w, this.h); }
                if (freezeTimer > 0) { ctx.strokeStyle = '#00ffff'; ctx.lineWidth = 1; ctx.strokeRect(this.x-2, this.y-2, this.w+4, this.h+4); }
                ctx.shadowBlur = 0;
            }
        }

        class PowerUp {
            constructor(x, y) {
                this.x = x; this.y = y; this.r = 18; this.speed = 2.5; // 道具下落也稍微慢一点
                const rand = Math.random();
                if (rand < 0.3) { this.type = 'SPEED'; this.color = '#ffff00'; this.text = 'S'; }
                else if (rand < 0.6) { this.type = 'MULTI'; this.color = '#00ff00'; this.text = 'M'; }
                else if (rand < 0.8) { this.type = 'HEAL'; this.color = '#ff3333'; this.text = '+'; }
                else { this.type = 'FREEZE'; this.color = '#00ffff'; this.text = 'F'; }
                this.markedForDeletion = false;
            }
            update() { this.y += this.speed; if (this.y > canvas.height) this.markedForDeletion = true; }
            draw() {
                ctx.fillStyle = this.color; ctx.beginPath(); ctx.arc(this.x, this.y, this.r, 0, Math.PI*2); ctx.fill();
                ctx.fillStyle = 'black'; ctx.font = 'bold 16px Arial'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillText(this.text, this.x, this.y);
            }
        }

        class Particle {
            constructor(x, y, color) {
                this.x = x; this.y = y; this.size = Math.random() * 3 + 1;
                this.vx = Math.random() * 6 - 3; this.vy = Math.random() * 6 - 3;
                this.color = color; this.life = 1.0;
            }
            update() { this.x += this.vx; this.y += this.vy; this.life -= 0.04; }
            draw() { ctx.globalAlpha = this.life; ctx.fillStyle = this.color; ctx.beginPath(); ctx.arc(this.x, this.y, this.size, 0, Math.PI*2); ctx.fill(); ctx.globalAlpha = 1.0; }
        }

        // --- Loop ---
        let player = new Player();
        let enemies = [];
        let particles = [];
        let powerUps = [];
        let enemyTimer = 0;

        function updateHpUI() {
            const bar = document.getElementById('hpBar');
            const pct = Math.max(0, (player.hp / player.maxHp) * 100);
            bar.style.width = pct + '%';
            if (pct < 30) bar.style.background = '#ff0000';
            else if (pct < 60) bar.style.background = '#ffff00';
            else bar.style.background = '#00ff00';
            document.getElementById('hpText').innerText = 'HP: ' + Math.floor(pct) + '%';
        }

        function spawnEnemies() {
            if (freezeTimer > 0) return;
            if (enemyTimer > 60 - Math.min(score/200, 40)) { // 刷新间隔稍微变长一点点
                enemies.push(new Enemy()); enemyTimer = 0; 
            }
            else enemyTimer++;
        }

        function checkCollisions() {
            powerUps.forEach(p => {
                if (Math.hypot(player.x + player.w/2 - p.x, player.y + player.h/2 - p.y) < player.w/2 + p.r) {
                    player.activateBuff(p.type); p.markedForDeletion = true; score += 50;
                }
            });
            enemies.forEach(enemy => {
                if (Math.hypot(player.x + player.w/2 - (enemy.x + enemy.w/2), player.y + player.h/2 - (enemy.y + enemy.h/2)) < player.w/2 + enemy.w/2) {
                    enemy.markedForDeletion = true; player.takeDamage(30);
                    for(let i=0; i<15; i++) particles.push(new Particle(enemy.x, enemy.y, 'red'));
                }
                player.bullets.forEach(bullet => {
                    if (bullet.x > enemy.x && bullet.x < enemy.x + enemy.w && bullet.y > enemy.y && bullet.y < enemy.y + enemy.h) {
                        bullet.markedForDeletion = true; enemy.hp--;
                        if (enemy.hp <= 0) {
                            enemy.markedForDeletion = true; score += enemy.scoreVal;
                            if (enemy.isSpecial) powerUps.push(new PowerUp(enemy.x + enemy.w/2, enemy.y + enemy.h/2));
                            for(let i=0; i<8; i++) particles.push(new Particle(enemy.x, enemy.y, enemy.color));
                        }
                    }
                });
            });
        }

        function endGame() {
            gameRunning = false;
            document.getElementById('gameOver').style.display = 'block';
            document.getElementById('finalScore').innerText = 'Final Score: ' + score;
        }

        function resetGame() {
            gameRunning = true; score = 0; freezeTimer = 0;
            player = new Player(); enemies = []; particles = []; powerUps = [];
            document.getElementById('scoreBoard').innerText = 'SCORE: 0';
            document.getElementById('statusText').innerText = '';
            document.getElementById('gameOver').style.display = 'none';
            updateHpUI();
            animate();
        }

        function animate() {
            if (!gameRunning) return;
            ctx.fillStyle = 'rgba(0, 0, 0, 0.25)'; ctx.fillRect(0, 0, canvas.width, canvas.height);
            if (freezeTimer > 0) {
                freezeTimer--; if (freezeTimer === 0) document.getElementById('statusText').innerText = "";
                ctx.fillStyle = 'rgba(0, 255, 255, 0.05)'; ctx.fillRect(0, 0, canvas.width, canvas.height);
            }
            if (Math.random() < 0.3) { ctx.fillStyle = 'rgba(255,255,255,0.5)'; ctx.fillRect(Math.random()*canvas.width, Math.random()*canvas.height, 2, 2); }
            
            player.update(); player.draw();
            player.bullets.forEach((b, i) => { b.update(); b.draw(); if(b.markedForDeletion) player.bullets.splice(i,1); });
            spawnEnemies();
            enemies.forEach((e, i) => { e.update(); e.draw(); if(e.markedForDeletion) enemies.splice(i,1); });
            powerUps.forEach((p, i) => { p.update(); p.draw(); if(p.markedForDeletion) powerUps.splice(i,1); });
            particles.forEach((p, i) => { p.update(); p.draw(); if(p.life<=0) particles.splice(i,1); });
            
            checkCollisions();
            document.getElementById('scoreBoard').innerText = 'SCORE: ' + score;
            requestAnimationFrame(animate);
        }

        updateHpUI();
        animate();

    </script>
</body>
</html>
"""

components.html(game_html, height=800)