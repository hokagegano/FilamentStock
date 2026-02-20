/**
 * FilamentStock - Utilitaires JavaScript
 * Fonctions utilitaires pour l'interface utilisateur
 */

// Système de notifications toast
const Toast = {
    /**
     * Affiche une notification toast
     * @param {string} message - Message à afficher
     * @param {string} type - Type de notification (success, error, warning, info)
     * @param {number} duration - Durée d'affichage en ms (défaut: 3000)
     */
    show(message, type = 'info', duration = 3000) {
        const container = document.getElementById('toast-container') || this.createContainer();
        
        const toast = document.createElement('div');
        toast.className = `toast toast-${type} fade-in`;
        toast.innerHTML = `
            <div class="flex items-center gap-3 p-4 rounded-lg shadow-lg bg-white border-l-4 ${this.getBorderColor(type)}">
                <div class="flex-shrink-0">
                    ${this.getIcon(type)}
                </div>
                <div class="flex-1">
                    <p class="text-sm font-medium text-gray-900">${message}</p>
                </div>
                <button onclick="this.parentElement.parentElement.remove()" class="flex-shrink-0 text-gray-400 hover:text-gray-600">
                    <svg class="w-5 h-5" fill="currentColor" viewBox="0 0 20 20">
                        <path fill-rule="evenodd" d="M4.293 4.293a1 1 0 011.414 0L10 8.586l4.293-4.293a1 1 0 111.414 1.414L11.414 10l4.293 4.293a1 1 0 01-1.414 1.414L10 11.414l-4.293 4.293a1 1 0 01-1.414-1.414L8.586 10 4.293 5.707a1 1 0 010-1.414z" clip-rule="evenodd"></path>
                    </svg>
                </button>
            </div>
        `;
        
        container.appendChild(toast);
        
        // Auto-suppression après la durée spécifiée
        setTimeout(() => {
            toast.style.opacity = '0';
            setTimeout(() => toast.remove(), 300);
        }, duration);
    },
    
    createContainer() {
        const container = document.createElement('div');
        container.id = 'toast-container';
        container.className = 'fixed top-4 right-4 z-50 space-y-2';
        document.body.appendChild(container);
        return container;
    },
    
    getBorderColor(type) {
        const colors = {
            success: 'border-green-500',
            error: 'border-red-500',
            warning: 'border-yellow-500',
            info: 'border-blue-500'
        };
        return colors[type] || colors.info;
    },
    
    getIcon(type) {
        const icons = {
            success: '<svg class="w-6 h-6 text-green-500" fill="currentColor" viewBox="0 0 20 20"><path fill-rule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zm3.707-9.293a1 1 0 00-1.414-1.414L9 10.586 7.707 9.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z" clip-rule="evenodd"></path></svg>',
            error: '<svg class="w-6 h-6 text-red-500" fill="currentColor" viewBox="0 0 20 20"><path fill-rule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zM8.707 7.293a1 1 0 00-1.414 1.414L8.586 10l-1.293 1.293a1 1 0 101.414 1.414L10 11.414l1.293 1.293a1 1 0 001.414-1.414L11.414 10l1.293-1.293a1 1 0 00-1.414-1.414L10 8.586 8.707 7.293z" clip-rule="evenodd"></path></svg>',
            warning: '<svg class="w-6 h-6 text-yellow-500" fill="currentColor" viewBox="0 0 20 20"><path fill-rule="evenodd" d="M8.257 3.099c.765-1.36 2.722-1.36 3.486 0l5.58 9.92c.75 1.334-.213 2.98-1.742 2.98H4.42c-1.53 0-2.493-1.646-1.743-2.98l5.58-9.92zM11 13a1 1 0 11-2 0 1 1 0 012 0zm-1-8a1 1 0 00-1 1v3a1 1 0 002 0V6a1 1 0 00-1-1z" clip-rule="evenodd"></path></svg>',
            info: '<svg class="w-6 h-6 text-blue-500" fill="currentColor" viewBox="0 0 20 20"><path fill-rule="evenodd" d="M18 10a8 8 0 11-16 0 8 8 0 0116 0zm-7-4a1 1 0 11-2 0 1 1 0 012 0zM9 9a1 1 0 000 2v3a1 1 0 001 1h1a1 1 0 100-2v-3a1 1 0 00-1-1H9z" clip-rule="evenodd"></path></svg>'
        };
        return icons[type] || icons.info;
    }
};

// Utilitaires de formatage
const Format = {
    /**
     * Formate un poids en grammes
     * @param {number} grams - Poids en grammes
     * @returns {string} Poids formaté
     */
    weight(grams) {
        if (grams >= 1000) {
            return `${(grams / 1000).toFixed(2)} kg`;
        }
        return `${grams.toFixed(0)} g`;
    },
    
    /**
     * Formate un prix en euros
     * @param {number} price - Prix
     * @returns {string} Prix formaté
     */
    price(price) {
        return new Intl.NumberFormat('fr-FR', {
            style: 'currency',
            currency: 'EUR'
        }).format(price);
    },
    
    /**
     * Formate une date
     * @param {string|Date} date - Date à formater
     * @returns {string} Date formatée
     */
    date(date) {
        const d = new Date(date);
        return new Intl.DateTimeFormat('fr-FR', {
            year: 'numeric',
            month: 'long',
            day: 'numeric'
        }).format(d);
    },
    
    /**
     * Formate un pourcentage
     * @param {number} value - Valeur entre 0 et 1
     * @returns {string} Pourcentage formaté
     */
    percentage(value) {
        return `${(value * 100).toFixed(0)}%`;
    }
};

// Gestion des modales
const Modal = {
    /**
     * Ouvre une modale
     * @param {string} modalId - ID de la modale
     */
    open(modalId) {
        const modal = document.getElementById(modalId);
        if (modal) {
            modal.classList.remove('hidden');
            modal.classList.add('flex');
            document.body.style.overflow = 'hidden';
        }
    },
    
    /**
     * Ferme une modale
     * @param {string} modalId - ID de la modale
     */
    close(modalId) {
        const modal = document.getElementById(modalId);
        if (modal) {
            modal.classList.add('hidden');
            modal.classList.remove('flex');
            document.body.style.overflow = '';
        }
    },
    
    /**
     * Ferme toutes les modales
     */
    closeAll() {
        const modals = document.querySelectorAll('[data-modal]');
        modals.forEach(modal => {
            modal.classList.add('hidden');
            modal.classList.remove('flex');
        });
        document.body.style.overflow = '';
    }
};

// Utilitaires de validation
const Validate = {
    /**
     * Valide un email
     * @param {string} email - Email à valider
     * @returns {boolean}
     */
    email(email) {
        const re = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
        return re.test(email);
    },
    
    /**
     * Valide un nombre
     * @param {string|number} value - Valeur à valider
     * @param {number} min - Minimum (optionnel)
     * @param {number} max - Maximum (optionnel)
     * @returns {boolean}
     */
    number(value, min = null, max = null) {
        const num = parseFloat(value);
        if (isNaN(num)) return false;
        if (min !== null && num < min) return false;
        if (max !== null && num > max) return false;
        return true;
    },
    
    /**
     * Valide une couleur hexadécimale
     * @param {string} hex - Code couleur hex
     * @returns {boolean}
     */
    hexColor(hex) {
        const re = /^#[0-9A-F]{6}$/i;
        return re.test(hex);
    }
};

// Gestion du stockage local
const Storage = {
    /**
     * Sauvegarde une valeur dans le localStorage
     * @param {string} key - Clé
     * @param {any} value - Valeur
     */
    set(key, value) {
        try {
            localStorage.setItem(key, JSON.stringify(value));
        } catch (e) {
            console.error('Erreur lors de la sauvegarde:', e);
        }
    },
    
    /**
     * Récupère une valeur du localStorage
     * @param {string} key - Clé
     * @param {any} defaultValue - Valeur par défaut
     * @returns {any}
     */
    get(key, defaultValue = null) {
        try {
            const item = localStorage.getItem(key);
            return item ? JSON.parse(item) : defaultValue;
        } catch (e) {
            console.error('Erreur lors de la récupération:', e);
            return defaultValue;
        }
    },
    
    /**
     * Supprime une valeur du localStorage
     * @param {string} key - Clé
     */
    remove(key) {
        try {
            localStorage.removeItem(key);
        } catch (e) {
            console.error('Erreur lors de la suppression:', e);
        }
    },
    
    /**
     * Vide tout le localStorage
     */
    clear() {
        try {
            localStorage.clear();
        } catch (e) {
            console.error('Erreur lors du nettoyage:', e);
        }
    }
};

// Utilitaires de requêtes API
const API = {
    /**
     * Effectue une requête GET
     * @param {string} url - URL de l'API
     * @returns {Promise}
     */
    async get(url) {
        try {
            const response = await fetch(url);
            if (!response.ok) throw new Error(`HTTP error! status: ${response.status}`);
            return await response.json();
        } catch (e) {
            console.error('Erreur API GET:', e);
            Toast.show('Erreur lors de la récupération des données', 'error');
            throw e;
        }
    },
    
    /**
     * Effectue une requête POST
     * @param {string} url - URL de l'API
     * @param {object} data - Données à envoyer
     * @returns {Promise}
     */
    async post(url, data) {
        try {
            const response = await fetch(url, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify(data)
            });
            if (!response.ok) throw new Error(`HTTP error! status: ${response.status}`);
            return await response.json();
        } catch (e) {
            console.error('Erreur API POST:', e);
            Toast.show('Erreur lors de l\'envoi des données', 'error');
            throw e;
        }
    },
    
    /**
     * Effectue une requête PUT
     * @param {string} url - URL de l'API
     * @param {object} data - Données à envoyer
     * @returns {Promise}
     */
    async put(url, data) {
        try {
            const response = await fetch(url, {
                method: 'PUT',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify(data)
            });
            if (!response.ok) throw new Error(`HTTP error! status: ${response.status}`);
            return await response.json();
        } catch (e) {
            console.error('Erreur API PUT:', e);
            Toast.show('Erreur lors de la mise à jour', 'error');
            throw e;
        }
    },
    
    /**
     * Effectue une requête DELETE
     * @param {string} url - URL de l'API
     * @returns {Promise}
     */
    async delete(url) {
        try {
            const response = await fetch(url, {
                method: 'DELETE'
            });
            if (!response.ok) throw new Error(`HTTP error! status: ${response.status}`);
            return await response.json();
        } catch (e) {
            console.error('Erreur API DELETE:', e);
            Toast.show('Erreur lors de la suppression', 'error');
            throw e;
        }
    }
};

// Utilitaires de calcul pour les bobines
const SpoolUtils = {
    /**
     * Calcule le pourcentage de filament restant
     * @param {number} currentWeight - Poids actuel
     * @param {number} newWeight - Poids initial
     * @returns {number} Pourcentage entre 0 et 1
     */
    calculateRemaining(currentWeight, newWeight) {
        if (newWeight === 0) return 0;
        return Math.max(0, Math.min(1, currentWeight / newWeight));
    },
    
    /**
     * Détermine le niveau d'alerte pour une bobine
     * @param {number} percentage - Pourcentage restant (0-1)
     * @returns {string} 'high', 'medium', ou 'low'
     */
    getAlertLevel(percentage) {
        if (percentage > 0.5) return 'high';
        if (percentage > 0.2) return 'medium';
        return 'low';
    },
    
    /**
     * Calcule le coût par gramme
     * @param {number} price - Prix total
     * @param {number} weight - Poids en grammes
     * @returns {number}
     */
    costPerGram(price, weight) {
        if (weight === 0) return 0;
        return price / weight;
    }
};

// Exporter les utilitaires globalement
window.Toast = Toast;
window.Format = Format;
window.Modal = Modal;
window.Validate = Validate;
window.Storage = Storage;
window.API = API;
window.SpoolUtils = SpoolUtils;

// Initialisation au chargement de la page
document.addEventListener('DOMContentLoaded', () => {
    // Fermer les modales en cliquant en dehors
    document.addEventListener('click', (e) => {
        if (e.target.classList.contains('modal-backdrop')) {
            Modal.closeAll();
        }
    });
    
    // Gérer la touche Escape pour fermer les modales
    document.addEventListener('keydown', (e) => {
        if (e.key === 'Escape') {
            Modal.closeAll();
        }
    });
});
