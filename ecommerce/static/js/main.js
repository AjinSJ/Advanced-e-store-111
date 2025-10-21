// ===== GLOBAL VARIABLES =====
const API_BASE_URL = '/api/';
let cartAnimation = null;

// ===== DOCUMENT READY =====
$(document).ready(function() {
    initializeAnimations();
    initializeEventListeners();
    initializeSearch();
    initializeCart();
    initializeWishlist();
    initializeProductFilters();
});

// ===== ANIMATIONS =====
function initializeAnimations() {
    // Scroll animations
    $(window).scroll(function() {
        handleNavbarScroll();
        handleScrollAnimations();
    });

    // Initialize AOS (Animate On Scroll)
    initAOS();
}

function handleNavbarScroll() {
    if ($(window).scrollTop() > 50) {
        $('.navbar-custom').addClass('scrolled');
    } else {
        $('.navbar-custom').removeClass('scrolled');
    }
}

function handleScrollAnimations() {
    $('.animate-on-scroll').each(function() {
        const elementTop = $(this).offset().top;
        const elementBottom = elementTop + $(this).outerHeight();
        const viewportTop = $(window).scrollTop();
        const viewportBottom = viewportTop + $(window).height();

        if (elementBottom > viewportTop && elementTop < viewportBottom) {
            $(this).addClass('animated');
        }
    });
}

function initAOS() {
    // Simple AOS implementation
    const observer = new IntersectionObserver((entries) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                entry.target.classList.add('aos-animate');
            }
        });
    });

    document.querySelectorAll('[data-aos]').forEach(el => {
        observer.observe(el);
    });
}

// ===== SEARCH FUNCTIONALITY =====
function initializeSearch() {
    const $searchInput = $('.search-input');
    const $searchResults = $('.search-results');
    let searchTimeout;

    $searchInput.on('input', function() {
        clearTimeout(searchTimeout);
        const query = $(this).val().trim();

        if (query.length < 2) {
            $searchResults.hide();
            return;
        }

        searchTimeout = setTimeout(() => {
            performSearch(query);
        }, 300);
    });

    $searchInput.on('focus', function() {
        if ($(this).val().trim().length >= 2) {
            $searchResults.show();
        }
    });

    $(document).on('click', function(e) {
        if (!$(e.target).closest('.search-container').length) {
            $searchResults.hide();
        }
    });
}

function performSearch(query) {
    $.ajax({
        url: `${API_BASE_URL}search/suggestions/`,
        method: 'GET',
        data: { q: query },
        beforeSend: function() {
            $('.search-results').html('<div class="loading-spinner"></div>').show();
        },
        success: function(response) {
            displaySearchResults(response);
        },
        error: function(xhr, status, error) {
            console.error('Search error:', error);
            $('.search-results').hide();
        }
    });
}

function displaySearchResults(results) {
    const $resultsContainer = $('.search-results');
    
    if (results.length === 0) {
        $resultsContainer.html('<div class="p-3 text-muted">No results found</div>').show();
        return;
    }

    let html = '';
    results.forEach(product => {
        html += `
            <div class="search-result-item" data-product-id="${product.id}">
                <img src="${product.image}" alt="${product.name}" class="search-result-image">
                <div class="search-result-info">
                    <h6>${product.name}</h6>
                    <span class="price">$${product.price}</span>
                </div>
            </div>
        `;
    });

    $resultsContainer.html(html).show();
}

// ===== CART FUNCTIONALITY =====
function initializeCart() {
    // Cart item quantity handlers
    $(document).on('click', '.cart-item-increase', function() {
        const itemId = $(this).data('item-id');
        updateCartItem(itemId, 'increase');
    });

    $(document).on('click', '.cart-item-decrease', function() {
        const itemId = $(this).data('item-id');
        updateCartItem(itemId, 'decrease');
    });

    $(document).on('click', '.cart-item-remove', function() {
        const itemId = $(this).data('item-id');
        updateCartItem(itemId, 'remove');
    });

    // Clear cart
    $(document).on('click', '.clear-cart-btn', function() {
        clearCart();
    });
}

function addToCart(productId, quantity = 1) {
    showLoadingAnimation();
    
    $.ajax({
        url: `/cart/add/${productId}/`,
        method: 'POST',
        data: {
            quantity: quantity,
            csrfmiddlewaretoken: getCSRFToken()
        },
        success: function(response) {
            if (response.success) {
                updateCartUI(response);
                showSuccessMessage(response.message);
                playAddToCartAnimation();
            }
        },
        error: function(xhr, status, error) {
            showErrorMessage('Failed to add item to cart');
            console.error('Cart error:', error);
        },
        complete: function() {
            hideLoadingAnimation();
        }
    });
}

function updateCartItem(itemId, action) {
    $.ajax({
        url: `/cart/update/${itemId}/`,
        method: 'POST',
        data: {
            action: action,
            csrfmiddlewaretoken: getCSRFToken()
        },
        success: function(response) {
            if (response.success) {
                updateCartUI(response);
                if (action === 'remove') {
                    showSuccessMessage('Item removed from cart');
                }
            }
        },
        error: function(xhr, status, error) {
            showErrorMessage('Failed to update cart');
        }
    });
}

function clearCart() {
    if (!confirm('Are you sure you want to clear your cart?')) return;

    $.ajax({
        url: '/cart/clear/',
        method: 'POST',
        data: {
            csrfmiddlewaretoken: getCSRFToken()
        },
        success: function(response) {
            if (response.success) {
                updateCartUI({ total_items: 0, cart_total: 0 });
                showSuccessMessage('Cart cleared successfully');
            }
        },
        error: function(xhr, status, error) {
            showErrorMessage('Failed to clear cart');
        }
    });
}

function updateCartUI(data) {
    // Update cart badge
    $('.cart-items-count').text(data.total_items || 0);
    
    // Update cart totals if on cart page
    if ($('.cart-total').length) {
        $('.cart-total').text(`$${parseFloat(data.cart_total || 0).toFixed(2)}`);
        $('.cart-items-total').text(data.total_items || 0);
    }
}

// ===== WISHLIST FUNCTIONALITY =====
function initializeWishlist() {
    $(document).on('click', '.wishlist-btn', function(e) {
        e.preventDefault();
        const productId = $(this).data('product-id');
        toggleWishlist(productId, $(this));
    });
}

function toggleWishlist(productId, $button) {
    $.ajax({
        url: `/wishlist/toggle/${productId}/`,
        method: 'POST',
        data: {
            csrfmiddlewaretoken: getCSRFToken()
        },
        beforeSend: function() {
            $button.prop('disabled', true);
        },
        success: function(response) {
            if (response.success) {
                updateWishlistUI(response, $button);
                showSuccessMessage(response.message);
            }
        },
        error: function(xhr, status, error) {
            showErrorMessage('Failed to update wishlist');
        },
        complete: function() {
            $button.prop('disabled', false);
        }
    });
}

function updateWishlistUI(data, $button) {
    // Update wishlist badge
    $('.wishlist-items-count').text(data.wishlist_count || 0);
    
    // Update button state
    if (data.added) {
        $button.addClass('active').html('<i class="fas fa-heart"></i>');
    } else {
        $button.removeClass('active').html('<i class="far fa-heart"></i>');
    }
}

// ===== PRODUCT FILTERS =====
function initializeProductFilters() {
    const $filterForm = $('.product-filters');
    let filterTimeout;

    $filterForm.on('change', 'input, select', function() {
        clearTimeout(filterTimeout);
        filterTimeout = setTimeout(() => {
            applyFilters();
        }, 500);
    });

    // Price range slider
    const $priceRange = $('#price-range');
    if ($priceRange.length) {
        $priceRange.on('input', function() {
            $('#price-value').text(`$${this.value}`);
            applyFilters();
        });
    }
}

function applyFilters() {
    const formData = $('.product-filters').serialize();
    
    $.ajax({
        url: window.location.href,
        method: 'GET',
        data: formData,
        beforeSend: function() {
            $('.products-grid').addClass('loading');
        },
        success: function(response) {
            // This would typically return HTML or JSON with filtered products
            updateProductGrid(response);
        },
        error: function(xhr, status, error) {
            showErrorMessage('Failed to apply filters');
        },
        complete: function() {
            $('.products-grid').removeClass('loading');
        }
    });
}

// ===== ANIMATION EFFECTS =====
function playAddToCartAnimation() {
    // Create flying item animation
    const $animation = $('<div class="cart-animation">🛒</div>').appendTo('body');
    
    const startPos = $('.add-to-cart-btn').offset();
    const endPos = $('.cart-icon').offset();
    
    $animation.css({
        position: 'fixed',
        left: startPos.left,
        top: startPos.top,
        fontSize: '20px',
        zIndex: 10000,
        pointerEvents: 'none'
    });
    
    $animation.animate({
        left: endPos.left,
        top: endPos.top,
        fontSize: '10px',
        opacity: 0
    }, 1000, function() {
        $animation.remove();
    });
}

function showLoadingAnimation() {
    $('body').append('<div class="global-loading"><div class="loading-spinner"></div></div>');
}

function hideLoadingAnimation() {
    $('.global-loading').remove();
}

// ===== NOTIFICATION SYSTEM =====
function showSuccessMessage(message) {
    showNotification(message, 'success');
}

function showErrorMessage(message) {
    showNotification(message, 'error');
}

function showNotification(message, type = 'info') {
    const notification = $(`
        <div class="notification notification-${type}">
            <div class="notification-content">
                <i class="fas fa-${getNotificationIcon(type)}"></i>
                <span>${message}</span>
            </div>
            <button class="notification-close">&times;</button>
        </div>
    `);
    
    $('body').append(notification);
    
    // Animate in
    notification.css({ 
        transform: 'translateX(100%)',
        opacity: 0 
    }).animate({ 
        transform: 'translateX(0)',
        opacity: 1 
    }, 300);
    
    // Auto remove after 5 seconds
    setTimeout(() => {
        hideNotification(notification);
    }, 5000);
    
    // Close button
    notification.find('.notification-close').on('click', function() {
        hideNotification(notification);
    });
}

function hideNotification($notification) {
    $notification.animate({ 
        transform: 'translateX(100%)',
        opacity: 0 
    }, 300, function() {
        $(this).remove();
    });
}

function getNotificationIcon(type) {
    const icons = {
        success: 'check-circle',
        error: 'exclamation-circle',
        warning: 'exclamation-triangle',
        info: 'info-circle'
    };
    return icons[type] || 'info-circle';
}

// ===== UTILITY FUNCTIONS =====
function getCSRFToken() {
    return $('input[name="csrfmiddlewaretoken"]').val() || 
           $('meta[name="csrf-token"]').attr('content') ||
           document.cookie.match(/csrftoken=([^;]+)/)?.[1];
}

function formatPrice(price) {
    return new Intl.NumberFormat('en-US', {
        style: 'currency',
        currency: 'USD'
    }).format(price);
}

function debounce(func, wait) {
    let timeout;
    return function executedFunction(...args) {
        const later = () => {
            clearTimeout(timeout);
            func(...args);
        };
        clearTimeout(timeout);
        timeout = setTimeout(later, wait);
    };
}

// ===== EVENT LISTENERS =====
function initializeEventListeners() {
    // Product quick view
    $(document).on('click', '.quick-view-btn', function(e) {
        e.preventDefault();
        const productId = $(this).data('product-id');
        openQuickView(productId);
    });

    // Image zoom
    $(document).on('mouseenter', '.product-image', function() {
        $(this).addClass('zoomed');
    }).on('mouseleave', '.product-image', function() {
        $(this).removeClass('zoomed');
    });

    // Lazy loading images
    if ('IntersectionObserver' in window) {
        const imageObserver = new IntersectionObserver((entries, observer) => {
            entries.forEach(entry => {
                if (entry.isIntersecting) {
                    const img = entry.target;
                    img.src = img.dataset.src;
                    img.classList.remove('lazy');
                    imageObserver.unobserve(img);
                }
            });
        });

        document.querySelectorAll('img.lazy').forEach(img => {
            imageObserver.observe(img);
        });
    }
}

function openQuickView(productId) {
    // Implement quick view modal
    console.log('Opening quick view for product:', productId);
}

// ===== EXPORT FOR MODULE SUPPORT =====
if (typeof module !== 'undefined' && module.exports) {
    module.exports = {
        addToCart,
        toggleWishlist,
        showNotification
    };
}