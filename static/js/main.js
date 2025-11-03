document.addEventListener('DOMContentLoaded', () => {

    // ----- Mostrar formulario correcto en login -----
    const btnUsuario = document.getElementById('btnUsuario');
    const btnProfesional = document.getElementById('btnProfesional');
    const formUsuario = document.getElementById('formUsuario');
    const formProfesional = document.getElementById('formProfesional');

    if (btnUsuario && btnProfesional) {
        btnUsuario.addEventListener('click', () => {
            formUsuario.style.display = 'block';
            formProfesional.style.display = 'none';
        });

        btnProfesional.addEventListener('click', () => {
            formProfesional.style.display = 'block';
            formUsuario.style.display = 'none';
        });
    }

    // ----- Menú hamburguesa responsive -----
    const menuToggle = document.getElementById('mobile-menu');
    const menuLinks = document.querySelector('.menu-links');

    if (menuToggle && menuLinks) {
        menuToggle.addEventListener('click', () => {
            menuLinks.classList.toggle('active');
        });
    }

    // ----- Modal elegante de confirmación de cierre de sesión -----
    const logoutLink = document.getElementById('logout-link');
    const modal = document.getElementById('logout-modal');
    const confirmBtn = document.getElementById('confirm-logout');
    const cancelBtn = document.getElementById('cancel-logout');

    if (logoutLink && modal && confirmBtn && cancelBtn) {
        logoutLink.addEventListener('click', (event) => {
            event.preventDefault();
            modal.style.display = 'flex'; // Mostrar modal
        });

        cancelBtn.addEventListener('click', () => {
            modal.style.display = 'none'; // Cerrar modal
        });

        confirmBtn.addEventListener('click', () => {
            window.location.href = logoutLink.href; // Cerrar sesión
        });

        // Cerrar modal si se hace clic fuera del cuadro
        window.addEventListener('click', (event) => {
            if (event.target === modal) {
                modal.style.display = 'none';
            }
        });
    }

    // ----- Inicializar Select2 para especialidades -----
    if (window.jQuery && $('#especialidades').length) {
        $('#especialidades').select2({
            placeholder: "Selecciona especialidades",
            allowClear: true,
            tags: true // Permite agregar nuevas especialidades
        });
    }
});
