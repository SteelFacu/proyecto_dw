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

    if (logoutLink) {
        logoutLink.addEventListener('click', (e) => {
            e.preventDefault();

            // Evitar múltiples modales
            if (document.getElementById('logout-modal')) return;

            // Crear modal
            const modal = document.createElement('div');
            modal.id = 'logout-modal';
            modal.className = 'modal';
            modal.innerHTML = `
                <div class="modal-content">
                    <p>¿Seguro que deseas cerrar sesión?</p>
                    <div class="modal-buttons">
                        <button id="confirm-logout" class="btn-confirm">Sí, cerrar sesión</button>
                        <button id="cancel-logout" class="btn-cancel">Cancelar</button>
                    </div>
                </div>
            `;

            document.body.appendChild(modal);
            modal.style.display = 'flex';

            // Botón confirmar
            document.getElementById('confirm-logout').onclick = () => {
                window.location.href = logoutLink.href;
            };

            // Botón cancelar
            document.getElementById('cancel-logout').onclick = () => {
                modal.remove();
            };

            // Cerrar al hacer clic fuera
            modal.onclick = (ev) => {
                if (ev.target === modal) modal.remove();
            };

            // Cerrar con ESC
            const escHandler = (ev) => {
                if (ev.key === 'Escape') {
                    modal.remove();
                    document.removeEventListener('keydown', escHandler);
                }
            };
            document.addEventListener('keydown', escHandler);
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

    // ----- Modal para eliminar cuenta -----
    const deleteBtn = document.getElementById('delete-account-btn');
    const deleteModal = document.getElementById('delete-modal');
    const cancelDelete = document.getElementById('cancel-delete');
    const confirmDelete = document.getElementById('confirm-delete');
    const passwordInput = document.getElementById('delete-password');

    if (deleteBtn && deleteModal) {
        deleteBtn.addEventListener('click', () => {
            deleteModal.style.display = 'flex';
        });

        cancelDelete.addEventListener('click', () => {
            deleteModal.style.display = 'none';
        });

        // Habilitar el botón solo si hay texto en el input
        passwordInput.addEventListener('input', () => {
            confirmDelete.disabled = passwordInput.value.trim() === '';
        });

        confirmDelete.addEventListener('click', async () => {
            const password = passwordInput.value.trim();
            if (!password) return;

            const response = await fetch('/eliminar_cuenta', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ contrasena: password })
            });

            const result = await response.json();
            if (result.success) {
                alert('Cuenta eliminada correctamente.');
                window.location.href = '/';
            } else {
                alert(result.error);
            }
        });

        window.addEventListener('click', (event) => {
            if (event.target === deleteModal) {
                deleteModal.style.display = 'none';
            }
        });
    }

    document.addEventListener('DOMContentLoaded', () => {
    const buscarNombre = document.getElementById('buscarNombre');
    const filtrarEspecialidad = document.getElementById('filtrarEspecialidad');
    const btnBuscar = document.getElementById('btnBuscar');
    const tarjetas = document.querySelectorAll('.tarjeta-nutricionista');
    const mensaje = document.getElementById('mensajeSinResultados');

    function filtrar() {
        const texto = buscarNombre.value.toLowerCase().trim();
        const especialidad = filtrarEspecialidad.value.toLowerCase().trim();
        let visible = 0;

        tarjetas.forEach(tarjeta => {
            const nombre = tarjeta.dataset.nombre;
            const esp = tarjeta.dataset.especialidad;

            const coincideNombre = nombre.includes(texto);
            const coincideEsp = especialidad === "" || esp.includes(especialidad);

            if (coincideNombre && coincideEsp) {
                tarjeta.style.display = "block";
                visible++;
            } else {
                tarjeta.style.display = "none";
            }
        });

        mensaje.style.display = visible === 0 ? "block" : "none";
    }

    btnBuscar.addEventListener('click', filtrar);
});