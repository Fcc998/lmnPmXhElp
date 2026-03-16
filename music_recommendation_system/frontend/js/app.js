const API_BASE_URL = 'http://localhost:5000/api';

class MusicApp {
    constructor() {
        this.currentUser = null;
        this.currentPage = 1;
        this.currentMusic = null;
        this.isPlaying = false;
        this.currentRating = 0;
        
        this.init();
    }

    init() {
        this.loadUserFromStorage();
        this.bindEvents();
        this.loadHomePage();
        this.loadGenres();
    }

    bindEvents() {
        // 导航
        document.querySelectorAll('.nav-link').forEach(link => {
            link.addEventListener('click', (e) => {
                e.preventDefault();
                const page = e.target.dataset.page;
                this.navigateToPage(page);
            });
        });

        // 登录/注册弹窗
        document.getElementById('login-btn').addEventListener('click', () => this.showModal('login-modal'));
        document.getElementById('logout-btn').addEventListener('click', () => this.logout());
        document.getElementById('show-register').addEventListener('click', (e) => {
            e.preventDefault();
            this.hideModal('login-modal');
            this.showModal('register-modal');
        });
        document.getElementById('show-login').addEventListener('click', (e) => {
            e.preventDefault();
            this.hideModal('register-modal');
            this.showModal('login-modal');
        });

        // 关闭弹窗
        document.querySelectorAll('.close').forEach(close => {
            close.addEventListener('click', (e) => {
                e.target.closest('.modal').classList.remove('active');
            });
        });

        // 表单提交
        document.getElementById('login-form').addEventListener('submit', (e) => this.handleLogin(e));
        document.getElementById('register-form').addEventListener('submit', (e) => this.handleRegister(e));

        // 搜索
        document.getElementById('search-btn').addEventListener('click', () => this.searchMusic());
        document.getElementById('search-input').addEventListener('keypress', (e) => {
            if (e.key === 'Enter') this.searchMusic();
        });

        // 流派筛选
        document.getElementById('genre-filter').addEventListener('change', () => {
            this.currentPage = 1;
            this.loadLibrary();
        });

        // 分页
        document.getElementById('prev-page').addEventListener('click', () => {
            if (this.currentPage > 1) {
                this.currentPage--;
                this.loadLibrary();
            }
        });
        document.getElementById('next-page').addEventListener('click', () => {
            this.currentPage++;
            this.loadLibrary();
        });

        // 播放器控制
        document.getElementById('play-btn').addEventListener('click', () => this.togglePlay());
        document.getElementById('like-btn').addEventListener('click', () => this.likeMusic());
        document.getElementById('rate-btn').addEventListener('click', () => this.showRatingModal());

        // 评分
        document.querySelectorAll('.star').forEach(star => {
            star.addEventListener('click', (e) => {
                this.currentRating = parseInt(e.target.dataset.rating);
                this.updateStarDisplay();
            });
        });
        document.getElementById('submit-rating').addEventListener('click', () => this.submitRating());
    }

    // 页面导航
    navigateToPage(page) {
        document.querySelectorAll('.page').forEach(p => p.classList.remove('active'));
        document.querySelectorAll('.nav-link').forEach(l => l.classList.remove('active'));
        
        document.getElementById(`${page}-page`).classList.add('active');
        document.querySelector(`[data-page="${page}"]`).classList.add('active');

        switch(page) {
            case 'home':
                this.loadHomePage();
                break;
            case 'recommendations':
                this.loadRecommendations();
                break;
            case 'library':
                this.loadLibrary();
                break;
            case 'analysis':
                this.loadAnalysis();
                break;
        }
    }

    // 加载首页数据
    async loadHomePage() {
        await this.loadPopularMusic();
        await this.loadTrendingMusic();
    }

    async loadPopularMusic() {
        try {
            const response = await fetch(`${API_BASE_URL}/recommendations/popular?count=8`);
            const data = await response.json();
            this.renderMusicGrid('popular-music', data.popular_music);
        } catch (error) {
            console.error('Error loading popular music:', error);
        }
    }

    async loadTrendingMusic() {
        try {
            const response = await fetch(`${API_BASE_URL}/recommendations/trending?count=8`);
            const data = await response.json();
            this.renderMusicGrid('trending-music', data.trending_music);
        } catch (error) {
            console.error('Error loading trending music:', error);
        }
    }

    // 加载推荐
    async loadRecommendations() {
        if (!this.currentUser) {
            document.getElementById('recommended-music').innerHTML = 
                '<p style="text-align: center; color: #666;">请先登录以获取个性化推荐</p>';
            return;
        }

        try {
            const response = await fetch(`${API_BASE_URL}/recommendations/${this.currentUser.user_id}?count=12`);
            const data = await response.json();
            this.renderMusicGrid('recommended-music', data.recommendations);
        } catch (error) {
            console.error('Error loading recommendations:', error);
        }
    }

    // 加载音乐库
    async loadLibrary() {
        const genre = document.getElementById('genre-filter').value;
        const search = document.getElementById('search-input').value;
        
        let url = `${API_BASE_URL}/music?page=${this.currentPage}&per_page=12`;
        if (genre) url += `&genre=${genre}`;
        if (search) url += `&search=${search}`;

        try {
            const response = await fetch(url);
            const data = await response.json();
            this.renderMusicGrid('library-music', data.music);
            
            const totalPages = Math.ceil(data.total / data.per_page);
            document.getElementById('page-info').textContent = `第 ${data.page} 页 / 共 ${totalPages} 页`;
            document.getElementById('prev-page').disabled = data.page === 1;
            document.getElementById('next-page').disabled = data.page >= totalPages;
        } catch (error) {
            console.error('Error loading library:', error);
        }
    }

    // 加载流派列表
    async loadGenres() {
        try {
            const response = await fetch(`${API_BASE_URL}/music/genres`);
            const data = await response.json();
            const select = document.getElementById('genre-filter');
            data.genres.forEach(genre => {
                if (genre) {
                    const option = document.createElement('option');
                    option.value = genre;
                    option.textContent = genre;
                    select.appendChild(option);
                }
            });
        } catch (error) {
            console.error('Error loading genres:', error);
        }
    }

    // 搜索音乐
    searchMusic() {
        this.currentPage = 1;
        this.loadLibrary();
    }

    // 加载数据分析
    async loadAnalysis() {
        try {
            // 加载概览统计
            const overviewResponse = await fetch(`${API_BASE_URL}/analysis/overview`);
            const overview = await overviewResponse.json();
            document.getElementById('stat-users').textContent = overview.total_users;
            document.getElementById('stat-music').textContent = overview.total_music;
            document.getElementById('stat-behaviors').textContent = overview.total_behaviors;
            document.getElementById('stat-rating').textContent = overview.average_rating;

            // 加载图表
            await this.loadChart('genre_distribution', 'chart-genre');
            await this.loadChart('user_activity', 'chart-activity');
            await this.loadChart('top_artists', 'chart-artists');
            await this.loadChart('listening_patterns', 'chart-patterns');
        } catch (error) {
            console.error('Error loading analysis:', error);
        }
    }

    async loadChart(chartType, elementId) {
        try {
            const response = await fetch(`${API_BASE_URL}/analysis/chart/${chartType}`);
            const data = await response.json();
            document.getElementById(elementId).src = `data:image/png;base64,${data.chart}`;
        } catch (error) {
            console.error(`Error loading chart ${chartType}:`, error);
        }
    }

    // 渲染音乐网格
    renderMusicGrid(elementId, musicList) {
        const container = document.getElementById(elementId);
        if (!musicList || musicList.length === 0) {
            container.innerHTML = '<p style="text-align: center; color: #666;">暂无音乐</p>';
            return;
        }

        container.innerHTML = musicList.map(music => `
            <div class="music-card" data-id="${music._id}">
                <img src="${music.cover_url || 'https://via.placeholder.com/200x200/667eea/ffffff?text=Music'}" alt="${music.title}">
                <div class="music-card-info">
                    <div class="music-card-title">${music.title}</div>
                    <div class="music-card-artist">${music.artist}</div>
                    ${music.genre ? `<span class="music-card-genre">${music.genre}</span>` : ''}
                </div>
            </div>
        `).join('');

        // 添加点击事件
        container.querySelectorAll('.music-card').forEach(card => {
            card.addEventListener('click', () => {
                const musicId = card.dataset.id;
                this.playMusic(musicId);
            });
        });
    }

    // 播放音乐
    async playMusic(musicId) {
        try {
            const response = await fetch(`${API_BASE_URL}/music/${musicId}`);
            const music = await response.json();
            
            this.currentMusic = music;
            document.getElementById('player-title').textContent = music.title;
            document.getElementById('player-artist').textContent = music.artist;
            document.getElementById('player-cover').src = music.cover_url || 'https://via.placeholder.com/60x60/667eea/ffffff?text=Music';
            
            this.isPlaying = true;
            document.getElementById('play-btn').textContent = '⏸';

            // 记录播放行为
            if (this.currentUser) {
                await fetch(`${API_BASE_URL}/music/${musicId}/play`, {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ user_id: this.currentUser.user_id })
                });
            }
        } catch (error) {
            console.error('Error playing music:', error);
        }
    }

    // 播放控制
    togglePlay() {
        if (!this.currentMusic) return;
        
        this.isPlaying = !this.isPlaying;
        document.getElementById('play-btn').textContent = this.isPlaying ? '⏸' : '▶';
    }

    // 喜欢音乐
    async likeMusic() {
        if (!this.currentUser || !this.currentMusic) {
            alert('请先登录并播放音乐');
            return;
        }

        const likeBtn = document.getElementById('like-btn');
        likeBtn.classList.toggle('liked');
        likeBtn.textContent = likeBtn.classList.contains('liked') ? '♥' : '♡';
    }

    // 显示评分弹窗
    showRatingModal() {
        if (!this.currentUser || !this.currentMusic) {
            alert('请先登录并播放音乐');
            return;
        }
        this.showModal('rating-modal');
    }

    // 更新星星显示
    updateStarDisplay() {
        document.querySelectorAll('.star').forEach((star, index) => {
            if (index < this.currentRating) {
                star.classList.add('active');
            } else {
                star.classList.remove('active');
            }
        });
    }

    // 提交评分
    async submitRating() {
        if (!this.currentMusic || this.currentRating === 0) return;

        try {
            await fetch(`${API_BASE_URL}/music/${this.currentMusic._id}/rate`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    user_id: this.currentUser.user_id,
                    rating: this.currentRating
                })
            });

            this.hideModal('rating-modal');
            alert('评分成功！');
            this.currentRating = 0;
            this.updateStarDisplay();
        } catch (error) {
            console.error('Error submitting rating:', error);
        }
    }

    // 用户认证
    async handleLogin(e) {
        e.preventDefault();
        const username = document.getElementById('login-username').value;
        const password = document.getElementById('login-password').value;

        try {
            const response = await fetch(`${API_BASE_URL}/users/login`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ username, password })
            });

            const data = await response.json();
            if (response.ok) {
                this.currentUser = data;
                this.saveUserToStorage();
                this.updateUIForUser();
                this.hideModal('login-modal');
            } else {
                alert(data.error || '登录失败');
            }
        } catch (error) {
            console.error('Login error:', error);
            alert('登录失败，请检查网络连接');
        }
    }

    async handleRegister(e) {
        e.preventDefault();
        const username = document.getElementById('register-username').value;
        const email = document.getElementById('register-email').value;
        const password = document.getElementById('register-password').value;

        try {
            const response = await fetch(`${API_BASE_URL}/users/register`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ username, email, password })
            });

            const data = await response.json();
            if (response.ok) {
                alert('注册成功！请登录');
                this.hideModal('register-modal');
                this.showModal('login-modal');
            } else {
                alert(data.error || '注册失败');
            }
        } catch (error) {
            console.error('Register error:', error);
            alert('注册失败，请检查网络连接');
        }
    }

    logout() {
        this.currentUser = null;
        localStorage.removeItem('currentUser');
        this.updateUIForUser();
    }

    updateUIForUser() {
        if (this.currentUser) {
            document.getElementById('username-display').textContent = this.currentUser.username;
            document.getElementById('login-btn').style.display = 'none';
            document.getElementById('logout-btn').style.display = 'block';
        } else {
            document.getElementById('username-display').textContent = '';
            document.getElementById('login-btn').style.display = 'block';
            document.getElementById('logout-btn').style.display = 'none';
        }
    }

    saveUserToStorage() {
        localStorage.setItem('currentUser', JSON.stringify(this.currentUser));
    }

    loadUserFromStorage() {
        const user = localStorage.getItem('currentUser');
        if (user) {
            this.currentUser = JSON.parse(user);
            this.updateUIForUser();
        }
    }

    // 弹窗控制
    showModal(modalId) {
        document.getElementById(modalId).classList.add('active');
    }

    hideModal(modalId) {
        document.getElementById(modalId).classList.remove('active');
    }
}

// 初始化应用
document.addEventListener('DOMContentLoaded', () => {
    new MusicApp();
});
