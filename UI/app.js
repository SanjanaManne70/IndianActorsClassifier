Dropzone.autoDiscover = false;

function init() {

    let dz = new Dropzone("#dropzone", {
    url: "/fake-upload", // still required but unused
    autoProcessQueue: false,
    addRemoveLinks: true,
    init: function() {
        this.on("removedfile", function(file) {
            // Do nothing — prevents server call
        });
    },
    sending: function(file, xhr, formData) {
        xhr.abort(); // stops any attempt to send
    }
});
    

    
    dz.on("addedfile", function() {
        if (dz.files[1] != null) {
            dz.removeFile(dz.files[0]);        
        }
    });

    dz.on("complete", function (file) {
        let imageData = file.dataURL;
        var url = "http://127.0.0.1:5000/classify_image";

        $.post(url, { image_data: imageData }, function(data, status) {
            console.log(data);
            if (!data || data.length == 0) {
                $("#resultHolder").hide();
                $("#divClassTable").hide();                
                $("#error").show();
                return;
            }

            let match = null;
            let bestScore = -1;
            for (let i = 0; i < data.length; ++i) {
                let maxScoreForThisClass = Math.max(...data[i].class_probability);
                if (maxScoreForThisClass > bestScore) {
                    match = data[i];
                    bestScore = maxScoreForThisClass;
                }
            }

            if (match) {
                $("#error").hide();
                $("#resultHolder").show();
                $("#divClassTable").show();

                // Format class name nicely (replace underscores with spaces, capitalize words)
                let formattedName = match.class
                    .split('_')
                    .map(w => w.charAt(0).toUpperCase() + w.slice(1))
                    .join(' ');

                // Show only the predicted name as output
                $("#resultHolder").html(`<h3 class="text-success">${formattedName}</h3>`);

                // Update probability table
                let classDictionary = match.class_dictionary;
                for (let personName in classDictionary) {
                    let index = classDictionary[personName];
                    let probabilityScore = match.class_probability[index];
                    let elementName = "#score_" + personName;
                    $(elementName).html(probabilityScore);
                }
            }
        });
    });

    $("#submitBtn").on('click', function (e) {
        dz.processQueue();		
    });
}

$(document).ready(function() {
    console.log("ready!");
    $("#error").hide();
    $("#resultHolder").hide();
    $("#divClassTable").hide();
    init();
});
