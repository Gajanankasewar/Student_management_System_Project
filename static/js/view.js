
// let searchName = document.getElementById("searchName");
// let filterCourse = document.getElementById("filterCourse");

// function filterStudents() {

//     let name = searchName.value.toLowerCase();
//     let course = filterCourse.value;

//     let table = document.getElementById("studentTable");
//     let rows = table.getElementsByTagName("tbody")[0].getElementsByTagName("tr");

//     for (let i = 0; i < rows.length; i++) {

//         let studentName = rows[i].cells[1].innerText.toLowerCase();
//         let studentCourse = rows[i].cells[6].innerText;

//         if (studentName.includes(name) && (course === "" || studentCourse === course)) {
//             rows[i].style.display = "";
//         }
//         else {
//             rows[i].style.display = "none";
//         }
//     }
// }

// searchName.addEventListener("keyup", filterStudents);
// filterCourse.addEventListener("change", filterStudents);
