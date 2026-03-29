document.addEventListener('alpine:init', () => {
    Alpine.data('wellnestApp', () => ({
        view: 'login', // 'welcome', 'login', 'signup', 'dashboard'
        role: localStorage.getItem('wellnestRole') || null,
        username: localStorage.getItem('wellnestUser') || null,
        currentDate: new Date().toLocaleDateString('en-US', {
            weekday: 'long',
            year: 'numeric',
            month: 'long',
            day: 'numeric'
        }),

        init() {
            // If user is logged in, go to dashboard, otherwise show login
            if (this.role && this.username) {
                this.view = 'dashboard';
            } else {
                this.view = 'login';
            }
            // Set date to March 29, 2026 as in the image
            const mockDate = new Date('2026-03-29T12:00:00');
            this.currentDate = mockDate.toLocaleDateString('en-US', {
                weekday: 'long',
                year: 'numeric',
                month: 'long',
                day: 'numeric'
            });
        },

        handleLogin() {
            // Mock login. In a real app, this would involve a server call.
            this.role = 'member'; // Role for the dashboard view
            this.username = 'Sri Kiran';
            localStorage.setItem('wellnestRole', this.role);
            localStorage.setItem('wellnestUser', this.username);
            this.view = 'dashboard';
        },

        // This is for the button on the old welcome screen
        login() {
            this.view = 'login';
        },

        signup() {
             // Mock signup.
            this.role = 'member';
            this.username = 'New User';
            localStorage.setItem('wellnestRole', this.role);
            localStorage.setItem('wellnestUser', this.username);
            this.view = 'dashboard';
        },

        continueAsGuest() {
            this.role = 'guest';
            this.username = 'Guest';
            // Don't save guest sessions to localStorage
            this.view = 'dashboard';
        },

        logout() {
            this.role = null;
            this.username = null;
            localStorage.removeItem('wellnestRole');
            localStorage.removeItem('wellnestUser');
            this.view = 'login';
        }
    }));
});
