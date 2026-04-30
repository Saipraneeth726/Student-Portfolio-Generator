/* main.js — Portfolio Generator UI helpers */
'use strict';

document.addEventListener('DOMContentLoaded', function () {

    // Auto-dismiss success/info alerts after 4s
    document.querySelectorAll('.alert-success, .alert-info').forEach(function (el) {
        setTimeout(function () {
            try { bootstrap.Alert.getOrCreateInstance(el).close(); } catch(e) {}
        }, 4000);
    });

    // Tooltip init
    document.querySelectorAll('[data-bs-toggle="tooltip"]').forEach(function (el) {
        try { new bootstrap.Tooltip(el); } catch(e) {}
    });

});
