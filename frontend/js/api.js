/**
 * ARIC 360 – API Client
 * Connects frontend to FastAPI backend with fallback mock data.
 */

const API_BASE = 'http://127.0.0.1:8000/api';

const api = {
    // ── Auth ────────────────────────────────────────────────────────────────
    async login(email, password) {
        const resp = await fetch(`${API_BASE}/auth/login`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ email, password })
        });
        if (!resp.ok) throw new Error('Login failed');
        return resp.json();
    },

    // ── Dashboard ───────────────────────────────────────────────────────────
    async getDashboardStats() {
        try {
            const resp = await fetch(`${API_BASE}/dashboard/stats`);
            if (resp.ok) return resp.json();
        } catch (_) {}
        // Fallback mock
        return {
            total_circulars: 128,
            total_maps: 412,
            maps_completed: 198,
            maps_pending: 192,
            maps_overdue: 22,
            compliance_score: 97.8,
            total_penalty_exposure: 34500000,
            active_departments: 7
        };
    },

    async getActivityFeed(limit = 15) {
        try {
            const resp = await fetch(`${API_BASE}/dashboard/activity?limit=${limit}`);
            if (resp.ok) return resp.json();
        } catch (_) {}
        return [
            { id: 1, user: 'scheduler', action: 'CIRCULAR_DETECTED', details: 'New RBI circular: KYC Amendment – Re-KYC Timeline Revision', timestamp: new Date().toISOString() },
            { id: 2, user: 'AI', action: 'AI_PROCESS', details: 'AI generated 5 MAPs from circular KYC Amendment', timestamp: new Date().toISOString() },
            { id: 3, user: 'cco@abcbank.com', action: 'LOGIN', details: 'User Arun Kumar (CCO) logged in', timestamp: new Date().toISOString() },
            { id: 4, user: 'reviewer@abcbank.com', action: 'EVIDENCE_UPLOAD', details: "Evidence 'Updated_AML_Policy.pdf' uploaded for task TASK-002", timestamp: new Date().toISOString() },
            { id: 5, user: 'AI', action: 'EVIDENCE_VALIDATE', details: "Evidence 'AML_Training_Attendance.xlsx' validated: PASS", timestamp: new Date().toISOString() },
        ];
    },

    async getDepartmentScores() {
        try {
            const resp = await fetch(`${API_BASE}/dashboard/department-scores`);
            if (resp.ok) return resp.json();
        } catch (_) {}
        return [
            { department: 'Compliance', score: 98, total_maps: 45, completed_maps: 44 },
            { department: 'IT',         score: 94, total_maps: 60, completed_maps: 56 },
            { department: 'Operations', score: 91, total_maps: 80, completed_maps: 73 },
            { department: 'HR',         score: 85, total_maps: 34, completed_maps: 29 },
            { department: 'Risk',       score: 87, total_maps: 70, completed_maps: 61 },
            { department: 'Legal',      score: 76, total_maps: 55, completed_maps: 42 },
            { department: 'Finance',    score: 93, total_maps: 40, completed_maps: 37 },
        ];
    },

    // ── Circulars ───────────────────────────────────────────────────────────
    async getCirculars(params = {}) {
        try {
            const qs = new URLSearchParams(params).toString();
            const resp = await fetch(`${API_BASE}/circulars/?${qs}`);
            if (resp.ok) return resp.json();
        } catch (_) {}
        return [];
    },

    async uploadCircular(formData) {
        const resp = await fetch(`${API_BASE}/circulars/upload`, {
            method: 'POST',
            body: formData
        });
        if (!resp.ok) throw new Error('Upload failed');
        return resp.json();
    },

    async processCircular(circularId) {
        const resp = await fetch(`${API_BASE}/circulars/${circularId}/process`, { method: 'POST' });
        if (!resp.ok) throw new Error('Processing failed');
        return resp.json();
    },

    // ── MAPs ─────────────────────────────────────────────────────────────────
    async getMAPs(params = {}) {
        try {
            const qs = new URLSearchParams(params).toString();
            const resp = await fetch(`${API_BASE}/maps/?${qs}`);
            if (resp.ok) return resp.json();
        } catch (_) {}
        return [];
    },

    async getMAPStats() {
        try {
            const resp = await fetch(`${API_BASE}/maps/stats`);
            if (resp.ok) return resp.json();
        } catch (_) {}
        return { total: 412, completed: 198, pending: 112, in_progress: 80, overdue: 22 };
    },

    async updateMAPStatus(mapId, status) {
        const resp = await fetch(`${API_BASE}/maps/${mapId}/status?status=${status}`, { method: 'PATCH' });
        if (!resp.ok) throw new Error('Update failed');
        return resp.json();
    },

    // ── Tasks ─────────────────────────────────────────────────────────────────
    async getTasks(params = {}) {
        try {
            const qs = new URLSearchParams(params).toString();
            const resp = await fetch(`${API_BASE}/tasks/?${qs}`);
            if (resp.ok) return resp.json();
        } catch (_) {}
        return [];
    },

    // ── Evidence ──────────────────────────────────────────────────────────────
    async uploadEvidence(formData) {
        const resp = await fetch(`${API_BASE}/evidence/upload`, {
            method: 'POST',
            body: formData
        });
        if (!resp.ok) throw new Error('Evidence upload failed');
        return resp.json();
    },

    async validateEvidence(evidenceId) {
        const resp = await fetch(`${API_BASE}/evidence/${evidenceId}/validate`, { method: 'POST' });
        if (!resp.ok) throw new Error('Validation failed');
        return resp.json();
    },

    // ── Reports ───────────────────────────────────────────────────────────────
    async getComplianceSummary() {
        try {
            const resp = await fetch(`${API_BASE}/reports/compliance-summary`);
            if (resp.ok) return resp.json();
        } catch (_) {}
        return {};
    },

    // ── Admin ─────────────────────────────────────────────────────────────────
    async getDepartments() {
        try {
            const resp = await fetch(`${API_BASE}/admin/departments`);
            if (resp.ok) return resp.json();
        } catch (_) {}
        return [];
    },

    async saveSetting(key, value) {
        const resp = await fetch(`${API_BASE}/admin/settings`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ key, value })
        });
        return resp.json();
    },

    async seedDatabase() {
        const resp = await fetch(`${API_BASE}/admin/seed`, { method: 'POST' });
        return resp.json();
    },

    async chat(message) {
        try {
            const resp = await fetch(`${API_BASE}/admin/chat`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ message })
            });
            if (resp.ok) {
                const data = await resp.json();
                return data.reply;
            }
        } catch (_) {}
        return "I'm the ARIC 360 AI Assistant. Start the backend server and configure your Gemini API key in Settings to enable full AI capabilities.";
    },

    // ── Helper ────────────────────────────────────────────────────────────────
    getAuthHeader() {
        const token = localStorage.getItem('aric_token');
        return token ? { 'Authorization': `Bearer ${token}` } : {};
    }
};

// Make globally available
window.api = api;
