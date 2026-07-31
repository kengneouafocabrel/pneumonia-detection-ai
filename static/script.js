document.getElementById("uploadButton").addEventListener("click", function () {
  document.getElementById("fileInput").click();
});

// Real-time Image Preview
document
  .getElementById("fileInput")
  .addEventListener("change", function (event) {
    var file = event.target.files[0];
    var reader = new FileReader();
    reader.onload = function (e) {
      var imagePreview = document.getElementById("imagePreview");
      imagePreview.innerHTML =
        '<img src="' +
        e.target.result +
        '" alt="Image Preview" style="width: 100%; height: auto;" />';
    };
    reader.readAsDataURL(file);
  });

function displayResults() {
  var fileInput = document.getElementById("fileInput").files[0];
  var fullName = document.getElementById("fullName").value.trim();
  var dob = document.getElementById("dob").value.trim();
  var gender = document.getElementById("gender").value.trim();
  var phone = document.getElementById("phone").value.trim();
  var email = document.getElementById("email").value.trim();
  var address = document.getElementById("address").value.trim();

  // Check if all form fields are filled
  if (!fullName || !dob || !gender || !phone || !email || !address) {
    alert("Please fill out all the fields in the form before scanning.");
    return;
  }
  // Check if an image is selected
  if (!fileInput) {
    alert("Please select an image to upload.");
    return;
  }
  var formData = new FormData();
  formData.append("file", fileInput);
  formData.append("fullName", document.getElementById("fullName").value);
  formData.append("dob", document.getElementById("dob").value);
  formData.append("gender", document.getElementById("gender").value);
  formData.append("phone", document.getElementById("phone").value);
  formData.append("email", document.getElementById("email").value);
  formData.append("address", document.getElementById("address").value);

  var modal = document.getElementById("myModal");
  modal.style.display = "block";
  var span = document.getElementsByClassName("close")[0];
  span.onclick = function () {
    modal.style.display = "none";
  };
  window.onclick = function (event) {
    if (event.target == modal) {
      modal.style.display = "none";
    }
  };

  // Progress Indicator
  var progressIndicator = document.getElementById("progressIndicator");
  progressIndicator.style.display = "block";
  var progressBar = document.getElementById("progressBar");
  var progress = 0;
  var interval = setInterval(function () {
    progress += 10;
    progressBar.style.width = progress + "%";
    if (progress >= 100) {
      clearInterval(interval);
      progressIndicator.style.display = "none";
    }
  }, 500); // Adjust the interval and progress increment as needed

  // Send AJAX request to the server
  var xhr = new XMLHttpRequest();
  xhr.open("POST", "/upload", true);
  xhr.onreadystatechange = function () {
    if (xhr.readyState === XMLHttpRequest.DONE) {
      if (xhr.status === 200) {
        var result = JSON.parse(xhr.responseText);
        var diagnosisResult = result.result;
        document.getElementById("diagnosisResult").innerText =
          "Result: " + diagnosisResult;

        if (diagnosisResult === "PNEUMONIA") {
          document.getElementById("pneumoniaAudio").play();
          document.getElementById("treatmentTable").style.display = "block";
          document.getElementById("preventionMethods").style.display = "none";
          document.getElementById("diagnosisResult").style.color= "red";
        } else if (diagnosisResult === "NORMAL") {
          document.getElementById("noPneumoniaAudio").play();
          document.getElementById("treatmentTable").style.display = "none";
          document.getElementById("preventionMethods").style.display = "block";
          document.getElementById("diagnosisResult").style.color= "green";
        }
      } else {
        alert("Error: Unable to process the image.");
      }
    }
  };
  xhr.send(formData);
}
document.addEventListener("DOMContentLoaded", function () {
  // Handle form submission
  document
    .querySelector("form.form-login")
    .addEventListener("submit", function (event) {
      event.preventDefault();
      var username = document.querySelector("input[name='username']").value;
      var password = document.querySelector("input[name='password']").value;
      var account = document.querySelector("select[name='account']").value;

      // Perform AJAX login request
      var xhr = new XMLHttpRequest();
      xhr.open("POST", "/login", true);
      xhr.setRequestHeader("Content-Type", "application/json;charset=UTF-8");
      xhr.onreadystatechange = function () {
        if (xhr.readyState === XMLHttpRequest.DONE) {
          if (xhr.status === 200) {
            window.location.href =
              account === "TOP MANAGER" ? "/admin/index" : "/";
          } else {
            alert("Error: Unable to log in.");
          }
        }
      };
      xhr.send(
        JSON.stringify({
          username: username,
          password: password,
          account: account,
        })
      );
    });
});

document.addEventListener("DOMContentLoaded", function () {
  // Toggle dropdown menu when clicking profile icon
  const profileIcon = document.querySelector(".profile-icon");
  const dropdownMenu = document.querySelector(".dropdown-menu");

  profileIcon.addEventListener("click", function (event) {
    dropdownMenu.classList.toggle("show");
    event.stopPropagation(); // Prevent the event from bubbling up
  });

  // Close dropdown menu when clicking outside
  document.addEventListener("click", function (event) {
    if (!profileIcon.contains(event.target)) {
      dropdownMenu.classList.remove("show");
    }
  });
});
