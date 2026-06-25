// Variables globales
let notasActuales = {};
let elementoArrastrado = null;
let offsetX = 0;
let offsetY = 0;

// Inicializar cuando el DOM esté listo
document.addEventListener('DOMContentLoaded', function() {
    inicializarPostits();
    cargarNotas();
    initCrearNotaInline();
});

// Inicializar la funcionalidad de drag and drop para los post-its
function inicializarPostits() {
    const postits = document.querySelectorAll('.post-it');
    
    postits.forEach(postit => {
        postit.addEventListener('mousedown', iniciarArrastre);
        postit.addEventListener('touchstart', iniciarArrastroTouch);
    });
}

// Función para iniciar el arrastre con mouse
function iniciarArrastre(e) {
    if (e.target.closest('.post-it-close') || e.target.closest('.btn')) {
        return;
    }
    
    elementoArrastrado = this;
    
    // Guardamos la transformación previa y la quitamos un milisegundo 
    // para medir el rectángulo real del post-it sin la distorsión del rotate
    const transformacionPrevia = elementoArrastrado.style.transform;
    elementoArrastrado.style.transform = 'none';
    
    const rect = this.getBoundingClientRect();
    offsetX = e.clientX - rect.left;
    offsetY = e.clientY - rect.top;
    
    // Restauramos el estilo y añadimos clases visuales
    elementoArrastrado.style.transform = transformacionPrevia;
    elementoArrastrado.classList.add('active', 'dragging');
    
    document.addEventListener('mousemove', arrastrar);
    document.addEventListener('mouseup', terminarArrastre);
    
    e.preventDefault();
}

// Función para arrastrar (Mouse)
function arrastrar(e) {
    if (!elementoArrastrado) return;
    
    const pizarra = document.querySelector('.pizarra');
    const pizarraRect = pizarra.getBoundingClientRect();
    
    let x = e.clientX - pizarraRect.left - offsetX;
    let y = e.clientY - pizarraRect.top - offsetY;
    
    // Limitar los límites dentro de la pizarra
    x = Math.max(0, Math.min(x, pizarraRect.width - elementoArrastrado.offsetWidth));
    y = Math.max(0, Math.min(y, pizarraRect.height - elementoArrastrado.offsetHeight));
    
    // Usamos left y top directamente. Dejamos rotate(0deg) al mover 
    // para mantener el cursor perfectamente sincronizado
    elementoArrastrado.style.left = `${x}px`;
    elementoArrastrado.style.top = `${y}px`;
    elementoArrastrado.style.transform = `rotate(0deg)`;
    
    elementoArrastrado.dataset.x = x;
    elementoArrastrado.dataset.y = y;
}

// Función para terminar el arrastre (Mouse)
function terminarArrastre(e) {
    if (!elementoArrastrado) return;
    
    const id = elementoArrastrado.dataset.id;
    const x = parseInt(elementoArrastrado.dataset.x) || 0;
    const y = parseInt(elementoArrastrado.dataset.y) || 0;
    
    // Guardar la posición en el servidor
    guardarPosicion(id, x, y);
    
    // Devolvemos la rotación estética original al soltarlo
    elementoArrastrado.style.transform = `rotate(2deg)`;
    elementoArrastrado.classList.remove('active', 'dragging');
    elementoArrastrado = null;
    
    document.removeEventListener('mousemove', arrastrar);
    document.removeEventListener('mouseup', terminarArrastre);
}

// Versión touch del arrastre (para móviles)
function iniciarArrastroTouch(e) {
    if (e.target.closest('.btn-close') || e.target.closest('.btn')) {
        return;
    }
    
    elementoArrastrado = this;
    
    // Quitamos transformación temporalmente para medir bien el touch
    const transformacionPrevia = elementoArrastrado.style.transform;
    elementoArrastrado.style.transform = 'none';
    
    const touch = e.touches[0];
    const rect = this.getBoundingClientRect();
    offsetX = touch.clientX - rect.left;
    offsetY = touch.clientY - rect.top;
    
    elementoArrastrado.style.transform = transformacionPrevia;
    elementoArrastrado.classList.add('active', 'dragging');
    
    document.addEventListener('touchmove', arrastrarTouch);
    document.addEventListener('touchend', terminarArrastroTouch);
    
    e.preventDefault();
}

function arrastrarTouch(e) {
    if (!elementoArrastrado) return;
    
    const touch = e.touches[0];
    const pizarra = document.querySelector('.pizarra');
    const pizarraRect = pizarra.getBoundingClientRect();
    
    let x = touch.clientX - pizarraRect.left - offsetX;
    let y = touch.clientY - pizarraRect.top - offsetY;
    
    x = Math.max(0, Math.min(x, pizarraRect.width - elementoArrastrado.offsetWidth));
    y = Math.max(0, Math.min(y, pizarraRect.height - elementoArrastrado.offsetHeight));
    
    elementoArrastrado.style.left = `${x}px`;
    elementoArrastrado.style.top = `${y}px`;
    elementoArrastrado.style.transform = `rotate(0deg)`;
    
    elementoArrastrado.dataset.x = x;
    elementoArrastrado.dataset.y = y;
}

function terminarArrastroTouch(e) {
    if (!elementoArrastrado) return;
    
    const id = elementoArrastrado.dataset.id;
    const x = parseInt(elementoArrastrado.dataset.x) || 0;
    const y = parseInt(elementoArrastrado.dataset.y) || 0;
    
    guardarPosicion(id, x, y);
    
    elementoArrastrado.style.transform = `rotate(2deg)`;
    elementoArrastrado.classList.remove('active', 'dragging');
    elementoArrastrado = null;
    
    document.removeEventListener('touchmove', arrastrarTouch);
    document.removeEventListener('touchend', terminarArrastroTouch);
}

// Guardar la posición de una nota
function guardarPosicion(id, x, y) {
    fetch(`/notas/actualizar-posicion/${id}/`, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
            'X-CSRFToken': getCookie('csrftoken')
        },
        body: JSON.stringify({ x: x, y: y })
    })
    .catch(error => console.error('Error al guardar posición:', error));
}

// Cargar las notas (para mantener sincronizadas)
function cargarNotas() {
    fetch('/notas/api/notas/')
        .then(response => response.json())
        .then(data => {
            notasActuales = {};
            data.forEach(nota => {
                notasActuales[nota.id] = nota;
            });
        })
        .catch(error => console.error('Error al cargar notas:', error));
}

// Eliminar una nota
function eliminarNota(id) {
    if (confirm('¿Está seguro de que desea eliminar esta nota?')) {
        window.location.href = `/notas/eliminar/${id}/`;
    }
}

// Marcar una nota como completada
function toggleCompletada(id) {
    window.location.href = `/notas/marcar-completada/${id}/`;
}

// Inicializar el flujo de creación inline
function initCrearNotaInline() {
    const colorWheel = document.getElementById('colorWheelForm');
    const titleStep = document.querySelector('.crear-title');
    const contentStep = document.querySelector('.crear-content');
    const actions = document.querySelector('.crear-actions');
    const titleInput = document.getElementById('id_titulo');
    const contentInput = document.getElementById('id_contenido');
    const colorLabel = document.getElementById('newColorLabel');
    const colorSwatch = document.getElementById('newColorSwatch');
    const hiddenColor = document.getElementById('id_color');
    const crearPanel = document.getElementById('crearPanel');
    const toggleButton = document.getElementById('toggleCrearNota');
    const form = document.getElementById('crearNotaInline');
    const colorMap = {
        amarillo: '#FFF176',
        rosa: '#F06292',
        celeste: '#64B5F6',
        verde: '#81C784',
        naranja: '#FF8A65',
        purpura: '#BA68C8',
    };

    function showPanel() {
        crearPanel.classList.remove('d-none');
        toggleButton.textContent = 'Cerrar';
        resetSteps();
        if (colorWheel) {
            colorWheel.focus();
            updateColorStep();
        }
    }

    function hidePanel() {
        crearPanel.classList.add('d-none');
        toggleButton.textContent = '+ Nueva Nota';
    }

    function resetSteps() {
        titleStep.classList.add('d-none');
        contentStep.classList.add('d-none');
        actions.classList.add('d-none');
        if (titleInput) titleInput.value = '';
        if (contentInput) contentInput.value = '';
    }

    function hexToRgba(hex, alpha) {
        const normalized = hex.replace('#', '');
        const r = parseInt(normalized.slice(0, 2), 16);
        const g = parseInt(normalized.slice(2, 4), 16);
        const b = parseInt(normalized.slice(4, 6), 16);
        return `rgba(${r}, ${g}, ${b}, ${alpha})`;
    }

    function closestColor(hex) {
        let closest = 'amarillo';
        let minDist = Infinity;
        const target = hex.replace('#', '');
        const r1 = parseInt(target.slice(0, 2), 16);
        const g1 = parseInt(target.slice(2, 4), 16);
        const b1 = parseInt(target.slice(4, 6), 16);

        for (const [key, value] of Object.entries(colorMap)) {
            const color = value.replace('#', '');
            const r2 = parseInt(color.slice(0, 2), 16);
            const g2 = parseInt(color.slice(2, 4), 16);
            const b2 = parseInt(color.slice(4, 6), 16);
            const dist = Math.pow(r1 - r2, 2) + Math.pow(g1 - g2, 2) + Math.pow(b1 - b2, 2);
            if (dist < minDist) {
                minDist = dist;
                closest = key;
            }
        }
        return closest;
    }

    if (toggleButton) {
        toggleButton.addEventListener('click', function() {
            if (crearPanel.classList.contains('d-none')) {
                showPanel();
            } else {
                hidePanel();
            }
        });
    }

    function updatePanelColor(hex) {
        crearPanel.style.backgroundColor = hexToRgba(hex, 0.22);
        crearPanel.style.borderColor = hexToRgba(hex, 0.45);
        if (colorSwatch) colorSwatch.style.backgroundColor = hex;
    }

    function updateColorStep() {
        if (!colorWheel) return;
        const hex = colorWheel.value;
        const closest = closestColor(hex);
        if (hiddenColor) hiddenColor.value = closest;
        updatePanelColor(hex);
        if (colorLabel) {
            colorLabel.textContent = closest.charAt(0).toUpperCase() + closest.slice(1);
        }
        if (titleStep) titleStep.classList.remove('d-none');
        if (titleInput) {
            titleInput.focus();
            if (titleInput.value.trim().length > 0 && contentStep) {
                contentStep.classList.remove('d-none');
            }
        }
    }

    function handleColorKeydown(e) {
        if (e.key === 'Enter') {
            e.preventDefault();
            updateColorStep();
        }
    }

    function handleTitleKeydown(e) {
        if (e.key === 'Enter') {
            e.preventDefault();
            if (titleInput.value.trim().length > 0 && contentStep) {
                contentStep.classList.remove('d-none');
                if (contentInput) contentInput.focus();
            }
        }
    }

    function handleContentKeydown(e) {
        if (e.key === 'Enter') {
            e.preventDefault();
            if (contentInput.value.trim().length > 0) {
                if (actions) actions.classList.remove('d-none');
                if (form) form.submit();
            }
        }
    }

    function handleTitleInput() {
        if (titleInput.value.trim().length > 0 && contentStep) {
            contentStep.classList.remove('d-none');
        }
    }

    function handleContentInput() {
        if (contentInput.value.trim().length > 0 && actions) {
            actions.classList.remove('d-none');
        }
    }

    if (colorWheel) {
        colorWheel.addEventListener('input', updateColorStep);
        colorWheel.addEventListener('keydown', handleColorKeydown);
        updateColorStep();
    }

    if (titleInput) {
        titleInput.addEventListener('keydown', handleTitleKeydown);
        titleInput.addEventListener('input', handleTitleInput);
    }

    if (contentInput) {
        contentInput.addEventListener('keydown', handleContentKeydown);
        contentInput.addEventListener('input', handleContentInput);
    }
}

// Obtener el token CSRF
function getCookie(name) {
    let cookieValue = null;
    if (document.cookie && document.cookie !== '') {
        const cookies = document.cookie.split(';');
        for (let i = 0; i < cookies.length; i++) {
            const cookie = cookies[i].trim();
            if (cookie.substring(0, name.length + 1) === (name + '=')) {
                cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                break;
            }
        }
    }
    return cookieValue;
}