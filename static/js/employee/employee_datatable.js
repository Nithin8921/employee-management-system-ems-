// DataTable default options
var data_table_default_options = {
    'bProcessing': true,
    'bServerSide': true,
    'bAutoWidth': false,
    'pagingType': 'full_numbers',
    'iDisplayLength': 10,
    'aLengthMenu': [[10, 25, 50, 100], [10, 25, 50, 100]],
    'searching': true,
    'lengthChange': true,
    'info': true,
    'paging': true,
    'ordering': true,
    'responsive': true,
    'dom': 'lBfrtip',
    'buttons': []
};

// Load employee list using DataTable
var employee_list_table;

function load_employee_listing() {
    if (!employee_list_table) {
        var new_options = {};
        employee_list_table = $('#id_employee_list').DataTable($.extend(new_options, data_table_default_options, {
            "order": [[0, 'asc']],
            'searching': true,
            'lengthChange': true,
            "language": {
                "sLengthMenu": "Show _MENU_ entries",
                "searchPlaceholder": "Search employees...",
                "zeroRecords": "No employees found",
                "info": "Showing _START_ to _END_ of _TOTAL_ employees",
                "infoEmpty": "No employees available",
                "infoFiltered": "(filtered from _MAX_ total employees)"
            },
            columnDefs: [
                { targets: [0, 1, 2, 3, 4, 5], orderable: false }
            ],
            "ajax": {
                "url": API_URLS.employeeListDataTable,
                "type": "POST",
                "data": {
                    'csrfmiddlewaretoken': $("input[name='csrfmiddlewaretoken']").val()
                },
                "dataSrc": function (response) {
                    if (response.error) {
                        console.error('Error loading employees:', response.error);
                        return [];
                    }
                    return response.data;
                },
                "error": function (xhr, error, thrown) {
                    console.error('DataTable AJAX Error:', error);
                    Swal.fire('Error', 'Unable to load employees', 'error');
                }
            },
            "columnDefs": [
                {
                    "render": function (data, type, row) {
                        const employeeId = row[6];
                        return `
                            <button class="btn btn-sm btn-info edit-employee" data-emp-id="${employeeId}" title="Edit">
                                <i class="fas fa-edit"></i> Edit
                            </button>
                            <button class="btn btn-sm btn-danger delete-employee" data-emp-id="${employeeId}" title="Delete">
                                <i class="fas fa-trash"></i> Delete
                            </button>
                        `;
                    },
                    "targets": 6
                }
            ]
        }));

        // Attach event handlers
        attachEmployeeDataTableHandlers();

    } else {
        employee_list_table.ajax.url(API_URLS.employeeListDataTable).load();
    }
}

// Attach event handlers for employee list
function attachEmployeeDataTableHandlers() {
    // Edit employee
    $(document).on('click', '.edit-employee', function () {
        const employeeId = $(this).data('emp-id');
        loadEmployeeDetail(employeeId);
    });

    // Delete employee
    $(document).on('click', '.delete-employee', function () {
        const employeeId = $(this).data('emp-id');
        Swal.fire({
            title: 'Are you sure?',
            text: "You won't be able to revert this!",
            icon: 'warning',
            showCancelButton: true,
            confirmButtonColor: '#3085d6',
            cancelButtonColor: '#d33',
            confirmButtonText: 'Yes, delete it!'
        }).then((result) => {
            if (result.isConfirmed) {
                deleteEmployee(employeeId);
            }
        });
    });
}

// Load form fields for employee
function loadFormFields(formId, mode) {
    $.ajax({
        url: API_URLS.getFormFields,
        type: 'GET',
        data: { form_id: formId },
        dataType: 'json',
        success: function (response) {
            if (response.status === 1) {
                const fields = response.fields;
                let html = '';

                fields.forEach(field => {
                    html += generateFormField(field, mode);
                });

                if (mode === 'create') {
                    $('#dynamicFormFields').html(html);
                    $('#dynamicFormFieldsContainer').show();
                } else if (mode === 'edit') {
                    $('#editDynamicFormFields').html(html);
                }
            }
        }
    });
}

// Generate form field HTML
function generateFormField(field, mode) {
    const fieldId = `field_${field.id}`;
    const prefix = mode === 'edit' ? 'edit_' : '';
    const required = field.is_required ? 'required' : '';
    const requiredMark = field.is_required ? '<span class="text-danger">*</span>' : '';

    let html = `<div class="mb-3">
                    <label for="${prefix}${fieldId}" class="form-label">${field.field_name} ${requiredMark}</label>`;

    switch (field.field_type) {
        case 'text':
            html += `<input type="text" class="form-control form-field" id="${prefix}${fieldId}" name="${fieldId}" data-field-id="${field.id}" ${required}>`;
            break;
        case 'email':
            html += `<input type="email" class="form-control form-field" id="${prefix}${fieldId}" name="${fieldId}" data-field-id="${field.id}" ${required}>`;
            break;
        case 'number':
            html += `<input type="number" class="form-control form-field" id="${prefix}${fieldId}" name="${fieldId}" data-field-id="${field.id}" ${required}>`;
            break;
        case 'date':
            html += `<input type="date" class="form-control form-field" id="${prefix}${fieldId}" name="${fieldId}" data-field-id="${field.id}" ${required}>`;
            break;
        case 'textarea':
            html += `<textarea class="form-control form-field" id="${prefix}${fieldId}" name="${fieldId}" data-field-id="${field.id}" rows="3" ${required}></textarea>`;
            break;
        case 'select':
            html += `<select class="form-select form-field" id="${prefix}${fieldId}" name="${fieldId}" data-field-id="${field.id}" ${required}>
                        <option value="">-- Select --</option>
                     </select>`;
            break;
        case 'checkbox':
            html += `<input type="checkbox" class="form-check-input form-field" id="${prefix}${fieldId}" name="${fieldId}" data-field-id="${field.id}">`;
            break;
        case 'radio':
            html += `<div class="form-check">
                        <input type="radio" class="form-check-input form-field" id="${prefix}${fieldId}" name="${fieldId}" data-field-id="${field.id}" value="yes">
                        <label class="form-check-label" for="${prefix}${fieldId}">Yes</label>
                     </div>`;
            break;
        case 'file':
            html += `<input type="file" class="form-control form-field" id="${prefix}${fieldId}" name="${fieldId}" data-field-id="${field.id}">`;
            break;
    }

    html += `</div>`;
    return html;
}

// Save new employee
function saveEmployee() {
    const formData = {};
    const formFieldsData = {};

    // Collect basic info
    formData.employee_name = $('#employeeName').val();
    formData.employee_middle_name = $('#employeeMiddleName').val();
    formData.employee_last_name = $('#employeeLastName').val();
    formData.employee_username = $('#employeeUsername').val();
    formData.employee_address = $('#employeeAddress').val();
    formData.employee_age = $('#employeeAge').val();
    formData.employee_date_of_joining = $('#employeeDateOfJoining').val();
    formData.employee_designation = $('#employeeDesignation').val();
    formData.employee_gender = $('#employeeGender').val();
    formData.employee_phone = $('#employeePhone').val();
    formData.form_id = $('#employeeFormSelect').val();

    // Collect form fields
    $('#dynamicFormFields .form-field').each(function () {
        const fieldId = $(this).data('field-id');
        formFieldsData[fieldId] = $(this).val();
    });

    formData.form_fields_data = formFieldsData;

    $.ajax({
        url: API_URLS.employeeMasterSave,
        type: 'POST',
        contentType: 'application/json',
        headers: {
            'X-CSRFToken': $("input[name='csrfmiddlewaretoken']").val()
        },
        data: JSON.stringify(formData),
        dataType: 'json',
        success: function (response) {
            if (response.status === 1) {
                Swal.fire({
                    icon: 'success',
                    title: 'Success!',
                    text: response.message,
                });
                $('#createEmployeeForm')[0].reset();
                $('#dynamicFormFieldsContainer').hide();
                $('#createEmployeeModal').modal('hide');
                load_employee_listing();
            } else {
                Swal.fire('Error', response.message, 'error');
            }
        },
        error: function (xhr) {
            Swal.fire('Error', 'Error saving employee.', 'error');
        }
    });
}

// Load employee detail for editing
function loadEmployeeDetail(employeeId) {
    $.ajax({
        url: API_URLS.employeeDetail,
        type: 'GET',
        data: { employee_id: employeeId },
        dataType: 'json',
        success: function (response) {
            if (response.status === 1) {
                const emp = response.employee;

                $('#editEmployeeId').val(emp.id);
                $('#editEmployeeName').val(emp.firstname);
                $('#editEmployeeMiddleName').val(emp.middlename);
                $('#editEmployeeLastName').val(emp.lastname);
                $('#editEmployeeGender').val(emp.gender);
                $('#editEmployeeAge').val(emp.employee_age);
                $('#editEmployeePhone').val(emp.employee_mobile);
                $('#editEmployeeAddress').val(emp.employeeaddress);
                $('#editEmployeeDateOfJoining').val(emp.date_of_joining);
                $('#editEmployeeDesignation').val(emp.designation);

                // Load form fields
                loadFormFields(emp.form_id, 'edit');

                // Populate form field values
                setTimeout(() => {
                    response.fields.forEach(field => {
                        const fieldId = `edit_field_${field.id}`;
                        const value = emp.form_data[field.id];
                        $(`#${fieldId}`).val(value);
                    });
                }, 300);

                $('#editEmployeeModal').modal('show');
            } else {
                Swal.fire('Error', response.message, 'error');
            }
        }
    });
}

// Update employee
function updateEmployee() {
    const formData = {};
    const formFieldsData = {};

    formData.employee_id = $('#editEmployeeId').val();
    formData.employee_name = $('#editEmployeeName').val();
    formData.employee_middle_name = $('#editEmployeeMiddleName').val();
    formData.employee_last_name = $('#editEmployeeLastName').val();
    formData.employee_address = $('#editEmployeeAddress').val();
    formData.employee_age = $('#editEmployeeAge').val();
    formData.employee_date_of_joining = $('#editEmployeeDateOfJoining').val();
    formData.employee_designation = $('#editEmployeeDesignation').val();
    formData.employee_gender = $('#editEmployeeGender').val();
    formData.employee_phone = $('#editEmployeePhone').val();

    // Collect form fields
    $('#editDynamicFormFields .form-field').each(function () {
        const fieldId = $(this).data('field-id');
        formFieldsData[fieldId] = $(this).val();
    });

    formData.form_fields_data = formFieldsData;

    $.ajax({
        url: API_URLS.employeeUpdate,
        type: 'POST',
        contentType: 'application/json',
        headers: {
            'X-CSRFToken': $("input[name='csrfmiddlewaretoken']").val()
        },
        data: JSON.stringify(formData),
        dataType: 'json',
        success: function (response) {
            if (response.status === 1) {
                Swal.fire({
                    icon: 'success',
                    title: 'Success!',
                    text: response.message,
                });
                $('#editEmployeeForm')[0].reset();
                $('#editEmployeeModal').modal('hide');
                load_employee_listing();
            } else {
                Swal.fire('Error', response.message, 'error');
            }
        },
        error: function (xhr) {
            Swal.fire('Error', 'Error updating employee.', 'error');
        }
    });
}

// Delete employee
function deleteEmployee(employeeId) {
    $.ajax({
        url: API_URLS.employeeDelete,
        type: 'POST',
        contentType: 'application/json',
        headers: {
            'X-CSRFToken': $("input[name='csrfmiddlewaretoken']").val()
        },
        data: JSON.stringify({ employee_id: employeeId }),
        dataType: 'json',
        success: function (response) {
            if (response.status === 1) {
                Swal.fire({
                    icon: 'success',
                    title: 'Success!',
                    text: response.message,
                });
                load_employee_listing();
            } else {
                Swal.fire('Error', response.message, 'error');
            }
        },
        error: function (xhr) {
            Swal.fire('Error', 'Error deleting employee.', 'error');
        }
    });
}

// Initialize on document ready
$(document).ready(function () {
    // Load employee list
    load_employee_listing();

    // Form selection for new employee
    $('#employeeFormSelect').on('change', function () {
        const formId = $(this).val();
        if (formId) {
            loadFormFields(formId, 'create');
        } else {
            $('#dynamicFormFieldsContainer').hide();
        }
    });

    // Create employee form submission
    $('#createEmployeeForm').on('submit', function (e) {
        e.preventDefault();
        saveEmployee();
    });

    // Edit employee form submission
    $('#editEmployeeForm').on('submit', function (e) {
        e.preventDefault();
        updateEmployee();
    });
});
