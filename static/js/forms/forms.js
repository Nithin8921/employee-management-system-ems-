
$('#id_add_form').on('click', function(e) {
    e.preventDefault();
    $('#id_add_form').attr('disabled', true);
    $.ajax({
        type: "POST",
        url: $('form#id_save_form_master_form').attr('action'),
        cache: false,
        headers: { "X-CSRFToken": $("input[name='csrfmiddlewaretoken']").val() },
        data: $('form#id_save_form_master_form').serialize(),
        success: function(response) {
              
            if (response.status == 1) {
                toastr.success('Form Added Successfully');
                $('#id_save_form_master_form')[0].reset();
                load_form_master_listing();
            } else if (response.status == 0) {
                $('#id_add_form').attr('disabled', false); 
                // toastr.error(response.message);
                toastr.error('Unable to add form');
            } else if (response.status == -1) {
                $('#id_add_form').attr('disabled', false); //save button enabled
                toastr.info(response.message);
            } else {
                $('#id_add_form').attr('disabled', false); //save button enabled
                toastr.error('Unable to add form');
            }      
        },
        error: function(error) {
            $('#id_add_form').attr('disabled', false); //save button enabled
            toastr.error('Unable to add form');
        }
    });
});

function load_form_master_listing() {
    $.ajax({
        type: "GET",
        url: "/forms/form-master-listing/",
        cache: false,
        success: function(response) {
            if (!check_error_403(response))
                return false;
            if (!check_error_401(response))
                return false;
            console.log(response);

            $('#id_form_master_listing_div').html(response);
        },
        error: function(error) {
            toastr.error(gettext('Unable to load form listing'));
        }
    });
}

// Load form listing on page load
$(document).ready(function() {
    load_form_master_listing();
});