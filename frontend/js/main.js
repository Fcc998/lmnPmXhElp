const API_BASE = '/api';
let currentUser = null;
let currentRecType = 'hybrid';
let isPlaying = false;

document.addEventListener('DOMContentLoaded', function() {
    initApp();
});

function initApp() {
    initNavigation();
    initEventListeners();
    loadPopularMusic();
    loadMusicLibrary();
    initCharts();
    checkLoginStatus();
}

function initNavigation() {
    document.querySelectorAll('.nav-link').forEach(link => {
        link.addEventListener('click', function(e) {
            e.preventDefault();
            document.querySelectorAll('.nav-link').forEach(l => l.classList.remove('active'));
            this.classList.add('active');
            
            document.querySelectorAll('.section').forEach(s => s.style.display = 'none');
            const section = this.getAttribute('data-section');
            document.getElementById(section + 'Section').style.display = 'block';
        });
    });
}

function initEventListeners() {
    document.getElementById('searchBtn').addEventListener('click', searchMusic);
    document.getElementById('searchInput').addEventListener('keyup', function(e) {
        if (e.key === 'Enter') searchMusic();
    });
    
    document.getElementById('loginBtn').addEventListener('click', login);
    document.getElementById('playPauseBtn').addEventListener('click', togglePlay);
    
    document.querySelectorAll('.rec-type-btn').forEach(btn => {
        btn.addEventListener('click', function() {
            document.querySelectorAll('.rec-type-btn').forEach(b => {
                b.classList.remove('btn-primary');
                b.classList.add('btn-outline-secondary');
            });
            this.classList.remove('btn-outline-secondary');
            this.classList.add('btn-primary');
            currentRecType = this.getAttribute('data-type');
            loadRecommendations();
        });
    });
    
    document.getElementById('musicSearch').addEventListener('input', filterMusic);
    document.getElementById('genreFilter').addEventListener('change', filterMusic);
    
    document.getElementById('initDataBtn').addEventListener('click', initData);
}

async function apiRequest(url, options = {}) {
    try {
        const response = await fetch(API_BASE + url, {
            headers: { 'Content-Type': 'application/json' },
            ...options
        });
        return await response.json();
    } catch (error) {
        console.error('API Error:', error);
        return null;
    }
}

async function initData() {
    const result = await apiRequest('/init_data');
    if (result) {
        alert('数据初始化成功！');
        loadPopularMusic();
        loadMusicLibrary();
    }
}

async function login() {
    const username = document.getElementById('username').value;
    const password = document.getElementById('password').value;
    
    const result = await apiRequest('/login', {
        method: 'POST',
        body: JSON.stringify({ username, password })
    });
    
    if (result && result.status === 'success') {
        currentUser = result.user;
        updateUserUI();
        bootstrap.Modal.getInstance(document.getElementById('loginModal')).hide();
        loadRecommendations();
        alert('登录成功！');
    } else {
        alert('用户名或密码错误！');
    }
}

function updateUserUI() {
    const userInfo = document.getElementById('userInfo');
    if (currentUser) {
        userInfo.innerHTML = `
            <span>欢迎, ${currentUser.name || currentUser.username}</span>
            <button class="btn btn-outline-light btn-sm ms-2" onclick="logout()">退出</button>
        `;
    } else {
        userInfo.innerHTML = `
            <span>未登录</span>
            <button class="btn btn-outline-light btn-sm ms-2" data-bs-toggle="modal" data-bs-target="#loginModal">登录</button>
        `;
    }
}

function logout() {
    currentUser = null;
    updateUserUI();
    document.getElementById('personalRecommendation').innerHTML = 
        '<p class="text-center text-muted">登录后查看个性化推荐</p>';
}

async function loadPopularMusic() {
    const music = await apiRequest('/music/popular');
    if (music && music.length) {
        renderMusicGrid(music, 'popularMusic');
    }
}

async function loadMusicLibrary() {
    const music = await apiRequest('/music');
    if (music && music.length) {
        renderMusicGrid(music, 'musicLibrary');
    }
}

async function searchMusic() {
    const keyword = document.getElementById('searchInput').value.trim();
    if (!keyword) return;
    
    const result = await apiRequest(`/music/search?keyword=${encodeURIComponent(keyword)}`);
    if (result) {
        renderMusicGrid(result, 'popularMusic');
        document.querySelector('[data-section="home"]').click();
    }
}

function filterMusic() {
    const search = document.getElementById('musicSearch').value.toLowerCase();
    const genre = document.getElementById('genreFilter').value;
    
    const items = document.querySelectorAll('#musicLibrary .music-item');
    items.forEach(item => {
        const title = item.querySelector('.music-title').textContent.toLowerCase();
        const artist = item.querySelector('.music-artist').textContent.toLowerCase();
        const itemGenre = item.getAttribute('data-genre');
        
        const matchesSearch = title.includes(search) || artist.includes(search);
        const matchesGenre = !genre || itemGenre === genre;
        
        item.style.display = matchesSearch && matchesGenre ? 'block' : 'none';
    });
}

async function loadRecommendations() {
    if (!currentUser) {
        document.getElementById('recommendationResults').innerHTML = 
            '<p class="text-center text-muted">请先登录查看推荐</p>';
        return;
    }
    
    const recs = await apiRequest(`/recommend/${currentUser._id}?type=${currentRecType}`);
    if (recs) {
        renderMusicGrid(recs, 'recommendationResults');
        renderMusicGrid(recs, 'personalRecommendation');
    }
}

function renderMusicGrid(musicList, containerId) {
    const container = document.getElementById(containerId);
    if (!container) return;
    
    container.innerHTML = '';
    
    musicList.forEach(music => {
        const item = document.createElement('div');
        item.className = 'music-item';
        item.setAttribute('data-genre', music.genre || '');
        item.innerHTML = `
            <div class="music-cover">
                <i class="fa fa-music"></i>
            </div>
            <div class="music-title" title="${music.title}">${music.title}</div>
            <div class="music-artist">${music.artist || '未知'}</div>
        `;
        item.addEventListener('click', () => playMusic(music));
        container.appendChild(item);
    });
}

function playMusic(music) {
    document.getElementById('playerInfo').innerHTML = `
        <strong>${music.title}</strong> - ${music.artist || '未知'}
    `;
    isPlaying = true;
    document.getElementById('playPauseBtn').innerHTML = '<i class="fa fa-pause"></i>';
    
    if (currentUser) {
        apiRequest('/behavior', {
            method: 'POST',
            body: JSON.stringify({
                user_id: currentUser._id,
                music_id: music._id,
                behavior_type: 'play'
            })
        });
    }
    
    addToRecent(music);
}

function togglePlay() {
    isPlaying = !isPlaying;
    document.getElementById('playPauseBtn').innerHTML = 
        isPlaying ? '<i class="fa fa-pause"></i>' : '<i class="fa fa-play"></i>';
}

function addToRecent(music) {
    const recent = document.getElementById('recentPlayed');
    const item = document.createElement('div');
    item.className = 'recent-item';
    item.innerHTML = `
        <div class="recent-cover"><i class="fa fa-music"></i></div>
        <div class="recent-info">
            <div class="recent-title">${music.title}</div>
            <div class="recent-artist">${music.artist || '未知'}</div>
        </div>
    `;
    item.addEventListener('click', () => playMusic(music));
    
    if (recent.querySelector('.text-muted')) {
        recent.innerHTML = '';
    }
    
    recent.insertBefore(item, recent.firstChild);
    
    if (recent.children.length > 5) {
        recent.removeChild(recent.lastChild);
    }
}

async function initCharts() {
    try {
        const stats = await apiRequest('/analysis/stats');
        if (stats) {
            renderGenreChart(stats.music_stats);
            renderBehaviorChart(stats.behavior_stats);
        }
    } catch (e) {
        console.log('Chart data not available');
    }
    
    const sampleData = {
        labels: ['流行', '民谣', '摇滚', '中国风', '影视原声'],
        datasets: [{
            data: [45, 25, 15, 10, 5],
            backgroundColor: ['#ff6384', '#36a2eb', '#ffce56', '#4bc0c0', '#9966ff']
        }]
    };
    
    new Chart(document.getElementById('genreChart'), {
        type: 'doughnut',
        data: sampleData,
        options: { responsive: true, maintainAspectRatio: false }
    });
}

function renderGenreChart(stats) {
    if (!stats || !stats.genres) return;
    
    const genres = Object.entries(stats.genres).slice(0, 5);
    const data = {
        labels: genres.map(g => g[0]),
        datasets: [{
            data: genres.map(g => g[1]),
            backgroundColor: ['#ff6384', '#36a2eb', '#ffce56', '#4bc0c0', '#9966ff']
        }]
    };
    
    new Chart(document.getElementById('genreDistribution'), {
        type: 'bar',
        data: data,
        options: { responsive: true, maintainAspectRatio: false }
    });
}

function renderBehaviorChart(stats) {
    if (!stats || !stats.behavior_types) return;
    
    const types = Object.entries(stats.behavior_types);
    new Chart(document.getElementById('behaviorChart'), {
        type: 'pie',
        data: {
            labels: types.map(t => t[0]),
            datasets: [{
                data: types.map(t => t[1]),
                backgroundColor: ['#36a2eb', '#ff6384', '#4bc0c0', '#ffce56']
            }]
        },
        options: { responsive: true, maintainAspectRatio: false }
    });
}

function checkLoginStatus() {
    const savedUser = localStorage.getItem('currentUser');
    if (savedUser) {
        currentUser = JSON.parse(savedUser);
        updateUserUI();
    }
}

document.querySelectorAll('.nav-link').forEach(link => {
    link.addEventListener('click', function(e) {
        e.preventDefault();
        document.querySelectorAll('.nav-link').forEach(l => l.classList.remove('active'));
        this.classList.add('active');
        
        document.querySelectorAll('.section').forEach(s => s.style.display = 'none');
        const section = this.getAttribute('data-section');
        document.getElementById(section + 'Section').style.display = 'block';
        
        if (section === 'recommendation') {
            loadRecommendations();
        }
    });
});
