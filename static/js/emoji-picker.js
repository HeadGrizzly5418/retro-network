/**
 * Emoji Picker для Ретро Сети
 */

const emojis = {
    'Улыбки': ['😀', '😃', '😄', '😁', '😅', '😂', '🤣', '😊', '😇', '🙂', '😉', '😌', '😍', '🥰', '😘', '😗', '😙', '😚', '😋', '😛', '😜', '🤪', '😝', '🤑', '🤗', '🤭', '🤫', '🤔', '🤐', '🤨', '😐', '😑', '😶', '😏', '😒', '🙄', '😬', '🤥', '😌', '😔', '😪', '🤤', '😴', '😷', '🤒', '🤕', '🤢', '🤮', '🤧', '🥵', '🥶', '🥴', '😵', '🤯', '🤠', '🥳', '😎', '🤓', '🧐'],
    'Жесты': ['👍', '👎', '👌', '✌️', '🤞', '🤟', '🤘', '🤙', '👈', '👉', '👆', '👇', '☝️', '✋', '🤚', '🖐', '🖖', '👋', '🤝', '✊', '👊', '🤛', '🤜', '👏', '🙌', '👐', '🤲', '🙏', '💪', '🦾'],
    'Сердца': ['❤️', '🧡', '💛', '💚', '💙', '💜', '🖤', '🤍', '🤎', '💔', '❣️', '💕', '💞', '💓', '💗', '💖', '💘', '💝', '💟', '♥️'],
    'Ретро': ['🎮', '🕹️', '👾', '👾', '🖥️', '💻', '⌨️', '📱', '💾', '💿', '📀', '📼', '📷', '📸', '📺', '📻', '🎙️', '🎚️', '🎛️', '⏱️', '⏲️', '⏰', '🕰️', '📡', '🔌', '💡', '🔦', '🏮', '💎', '🔮', '🎪', '🎭', '🎨', '🎰', '🎲', '🧩', '🧸', '♠️', '♥️', '♦️', '♣️', '♟️', '🎯', '🎳', '🏆', '🏅', '🥇', '🥈', '🥉'],
    'Еда': ['🍕', '🍔', '🍟', '🌭', '🍿', '🧂', '🥓', '🥚', '🍳', '🧇', '🥞', '🧈', '🍞', '🥐', '🥖', '🥨', '🧀', '🥗', '🥙', '🥪', '🌮', '🌯', '🫔', '🥫', '🍝', '🍜', '🍲', '🍛', '🍣', '🍱', '🥟', '🦪', '🍤', '🍙', '🍚', '🍘', '🍥', '🥠', '🍢', '🍡', '🍧', '🍨', '🍦', '🥧', '🧁', '🍰', '🎂', '🍮', '🍭', '🍬', '🍫', '🍿', '🍩', '🍪', '🌰', '🥜', '🍯', '🥛', '🍼', '☕', '🍵', '🧃', '🥤', '🍶', '🍺', '🍻', '🥂', '🍷', '🥃', '🍸', '🍹', '🧉', '🍾'],
    'Животные': ['🐶', '🐱', '🐭', '🐹', '🐰', '🦊', '🐻', '🐼', '🐨', '🐯', '🦁', '🐮', '🐷', '🐸', '🐵', '🙈', '🙉', '🙊', '🐒', '🐔', '🐧', '🐦', '🐤', '🐣', '🐥', '🦆', '🦅', '🦉', '🦇', '🐺', '🐗', '🐴', '🦄', '🐝', '🐛', '🦋', '🐌', '🐞', '🐜', '🦟', '🦗', '🕷️', '🦂', '🐢', '🐍', '🦎', '🦖', '🦕', '🐙', '🦑', '🦐', '🦞', '🦀', '🐡', '🐠', '🐟', '🐬', '🐳', '🐋', '🦈', '🐊', '🐅', '🐆', '🦓', '🦍', '🦧', '🐘', '🦛', '🦏', '🐪', '🐫', '🦒', '🦘', '🐃', '🐂', '🐄', '🐎', '🐖', '🐏', '🐑', '🦙', '🐐', '🦌', '🐕', '🐩', '🦮', '🐈', '🐓', '🦃', '🦚', '🦜', '🦢', '🦩', '🐇', '🦝', '🦨', '🦡', '🦦', '🦥']
};

const stickers = [
    { id: 1, emoji: '🎮', name: 'Gaming' },
    { id: 2, emoji: '👾', name: 'Space Invader' },
    { id: 3, emoji: '🤖', name: 'Robot' },
    { id: 4, emoji: '👾', name: 'Alien' },
    { id: 5, emoji: '👻', name: 'Ghost' },
    { id: 6, emoji: '💀', name: 'Skull' },
    { id: 7, emoji: '🎃', name: 'Pumpkin' },
    { id: 8, emoji: '🦄', name: 'Unicorn' },
    { id: 9, emoji: '🌈', name: 'Rainbow' },
    { id: 10, emoji: '⭐', name: 'Star' },
    { id: 11, emoji: '🌟', name: 'Glow Star' },
    { id: 12, emoji: '✨', name: 'Sparkles' },
    { id: 13, emoji: '💫', name: 'Dizzy' },
    { id: 14, emoji: '🎉', name: 'Party' },
    { id: 15, emoji: '🎊', name: 'Confetti' },
    { id: 16, emoji: '🎁', name: 'Gift' },
    { id: 17, emoji: '🎈', name: 'Balloon' },
    { id: 18, emoji: '🎀', name: 'Ribbon' },
    { id: 19, emoji: '🏅', name: 'Medal' },
    { id: 20, emoji: '🏆', name: 'Trophy' }
];

class EmojiPicker {
    constructor(options) {
        this.input = options.input;
        this.onSelect = options.onSelect;
        this.picker = null;
        this.isOpen = false;
        this.currentTab = 'emoji';
    }
    
    create() {
        this.picker = document.createElement('div');
        this.picker.className = 'emoji-picker';
        this.picker.innerHTML = `
            <div class="emoji-picker-header">
                <button class="emoji-tab active" data-tab="emoji">😊</button>
                <button class="emoji-tab" data-tab="sticker">🎮</button>
            </div>
            <div class="emoji-picker-content">
                <div class="emoji-content active" id="emoji-content"></div>
                <div class="sticker-content" id="sticker-content"></div>
            </div>
        `;
        
        this.renderEmojis();
        this.renderStickers();
        this.attachEvents();
        
        document.body.appendChild(this.picker);
        this.hide();
    }
    
    renderEmojis() {
        const content = this.picker.querySelector('#emoji-content');
        
        for (const [category, emojiList] of Object.entries(emojis)) {
            const categoryDiv = document.createElement('div');
            categoryDiv.className = 'emoji-category';
            categoryDiv.innerHTML = `
                <div class="emoji-category-title">${category}</div>
                <div class="emoji-grid">
                    ${emojiList.map(emoji => `
                        <button class="emoji-btn" data-emoji="${emoji}">${emoji}</button>
                    `).join('')}
                </div>
            `;
            content.appendChild(categoryDiv);
        }
    }
    
    renderStickers() {
        const content = this.picker.querySelector('#sticker-content');
        content.innerHTML = `
            <div class="sticker-grid">
                ${stickers.map(sticker => `
                    <button class="sticker-btn" data-sticker="${sticker.emoji}" title="${sticker.name}">
                        <span class="sticker-emoji">${sticker.emoji}</span>
                    </button>
                `).join('')}
            </div>
        `;
    }
    
    attachEvents() {
        // Tab switching
        this.picker.querySelectorAll('.emoji-tab').forEach(tab => {
            tab.addEventListener('click', () => {
                this.picker.querySelectorAll('.emoji-tab').forEach(t => t.classList.remove('active'));
                tab.classList.add('active');
                
                const tabName = tab.dataset.tab;
                this.picker.querySelector('.emoji-content').classList.toggle('active', tabName === 'emoji');
                this.picker.querySelector('.sticker-content').classList.toggle('active', tabName === 'sticker');
            });
        });
        
        // Emoji selection
        this.picker.querySelectorAll('.emoji-btn').forEach(btn => {
            btn.addEventListener('click', () => {
                const emoji = btn.dataset.emoji;
                if (this.input) {
                    this.input.value += emoji;
                    this.input.focus();
                }
                if (this.onSelect) {
                    this.onSelect(emoji, 'emoji');
                }
            });
        });
        
        // Sticker selection
        this.picker.querySelectorAll('.sticker-btn').forEach(btn => {
            btn.addEventListener('click', () => {
                const sticker = btn.dataset.sticker;
                if (this.onSelect) {
                    this.onSelect(sticker, 'sticker');
                }
                this.hide();
            });
        });
        
        // Close on outside click
        document.addEventListener('click', (e) => {
            if (this.isOpen && !this.picker.contains(e.target)) {
                this.hide();
            }
        });
    }
    
    show(x, y) {
        this.picker.style.display = 'block';
        this.picker.style.left = `${x}px`;
        this.picker.style.top = `${y}px`;
        this.isOpen = true;
    }
    
    hide() {
        this.picker.style.display = 'none';
        this.isOpen = false;
    }
    
    toggle(x, y) {
        if (this.isOpen) {
            this.hide();
        } else {
            this.show(x, y);
        }
    }
}

// Export
window.EmojiPicker = EmojiPicker;
