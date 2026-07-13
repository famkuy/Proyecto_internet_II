document.addEventListener('DOMContentLoaded', function () {
    const pizarra = document.querySelector('.pizarra');
    const toggleButton = document.getElementById('toggleCrearNota');
    const crearPanel = document.getElementById('crearPanel');
    const navbarTitle = document.querySelector('.navbar-brand');

    if (toggleButton) {
        toggleButton.classList.add('d-none');
    }
    if (crearPanel) {
        crearPanel.classList.add('d-none');
    }
    if (navbarTitle) {
        navbarTitle.textContent = '🕒 Sistema TIC de Empleados';
    }

    if (pizarra) {
        initEmployeeTic(pizarra);
    }
});

function initEmployeeTic(root) {
    const STORAGE_KEY = 'tic-empleados-data';
    const defaultEmployees = [
        { id: 1, name: 'Ana Pérez', punches: [] },
        { id: 2, name: 'Carlos Ruiz', punches: [] },
        { id: 3, name: 'Laura Gómez', punches: [] },
    ];

    let employees = loadEmployees();

    root.classList.add('tic-employees-active');
    root.innerHTML = '';

    const header = document.createElement('div');
    header.className = 'tic-employee-header';
    header.innerHTML = `
        <div>
            <h2>Sistema de Registro de Empleados</h2>
            <p>Controla entradas y salidas en tiempo real.</p>
        </div>
        <div class="tic-summary">
            <span id="employeeCount">${employees.length} empleados</span>
            <button type="button" class="btn btn-sm btn-success" id="resetTic">Reiniciar fichajes</button>
        </div>
    `;

    const employeeList = document.createElement('div');
    employeeList.className = 'tic-employee-list';

    root.appendChild(header);
    root.appendChild(employeeList);

    const resetButton = header.querySelector('#resetTic');
    if (resetButton) {
        resetButton.addEventListener('click', function () {
            if (confirm('¿Deseas reiniciar todos los registros de fichaje?')) {
                employees = defaultEmployees.map(emp => ({ ...emp, punches: [] }));
                saveEmployees(employees);
                renderEmployees();
            }
        });
    }

    function loadEmployees() {
        const stored = localStorage.getItem(STORAGE_KEY);
        if (!stored) {
            localStorage.setItem(STORAGE_KEY, JSON.stringify(defaultEmployees));
            return defaultEmployees;
        }

        try {
            return JSON.parse(stored);
        } catch (e) {
            localStorage.setItem(STORAGE_KEY, JSON.stringify(defaultEmployees));
            return defaultEmployees;
        }
    }

    function saveEmployees(list) {
        localStorage.setItem(STORAGE_KEY, JSON.stringify(list));
    }

    function formatTime(timestamp) {
        const date = new Date(timestamp);
        return date.toLocaleTimeString('es-ES', { hour: '2-digit', minute: '2-digit' });
    }

    function getLastPunchText(employee) {
        const last = employee.punches.slice(-1)[0];
        return last ? `${last.type === 'in' ? 'Entrada' : 'Salida'} ${formatTime(last.time)}` : 'Sin fichajes';
    }

    function calculateTotalHours(employee) {
        let total = 0;
        for (let i = 0; i < employee.punches.length; i += 2) {
            const inPunch = employee.punches[i];
            const outPunch = employee.punches[i + 1];
            if (inPunch && outPunch && inPunch.type === 'in' && outPunch.type === 'out') {
                total += (outPunch.time - inPunch.time);
            }
        }
        return total / 1000 / 60 / 60;
    }

    function punchEmployee(id, type) {
        const employee = employees.find(emp => emp.id === id);
        if (!employee) {
            return;
        }

        const last = employee.punches.slice(-1)[0];
        if (type === 'in' && last && last.type === 'in') {
            alert('Ya has registrado una entrada. Marca salida antes.');
            return;
        }
        if (type === 'out' && (!last || last.type !== 'in')) {
            alert('No hay una entrada válida para marcar salida.');
            return;
        }

        employee.punches.push({ type, time: Date.now() });
        saveEmployees(employees);
        renderEmployees();
    }

    function renderEmployees() {
        employeeList.innerHTML = '';
        document.getElementById('employeeCount').textContent = `${employees.length} empleados`;

        employees.forEach(employee => {
            const card = document.createElement('article');
            card.className = 'tic-employee-card';

            const info = document.createElement('div');
            info.className = 'tic-employee-info';
            info.innerHTML = `
                <h3>${employee.name}</h3>
                <p class="tic-employee-status">${getLastPunchText(employee)}</p>
                <p class="tic-employee-total">Horas acumuladas: <strong>${calculateTotalHours(employee).toFixed(2)}</strong></p>
            `;

            const actions = document.createElement('div');
            actions.className = 'tic-employee-actions';

            const inButton = document.createElement('button');
            inButton.type = 'button';
            inButton.className = 'btn btn-sm btn-primary';
            inButton.textContent = 'Entrada';
            inButton.addEventListener('click', function () {
                punchEmployee(employee.id, 'in');
            });

            const outButton = document.createElement('button');
            outButton.type = 'button';
            outButton.className = 'btn btn-sm btn-warning';
            outButton.textContent = 'Salida';
            outButton.addEventListener('click', function () {
                punchEmployee(employee.id, 'out');
            });

            actions.appendChild(inButton);
            actions.appendChild(outButton);
            card.appendChild(info);
            card.appendChild(actions);
            employeeList.appendChild(card);
        });
    }

    renderEmployees();
}
