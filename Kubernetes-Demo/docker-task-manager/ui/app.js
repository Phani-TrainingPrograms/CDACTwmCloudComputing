$(function () {
    const apiBase = "/api";

    function showMessage(message, isError = false) {
        $("#message")
            .text(message)
            .toggleClass("error", isError)
            .toggleClass("success", !isError);
    }

    function loadTasks() {
        $("#taskList").text("Loading tasks...");

        $.ajax({
            url: `${apiBase}/tasks`,
            method: "GET",
            dataType: "json"
        })
        .done(function (tasks) {
            renderTasks(tasks);
        })
        .fail(function (xhr) {
            const message = xhr.responseJSON?.error || "Unable to load tasks.";
            $("#taskList").text(message);
        });
    }

    function renderTasks(tasks) {
        const list = $("#taskList");
        list.empty();

        if (!tasks.length) {
            list.text("No tasks available. Add your first task.");
            return;
        }

        tasks.forEach(function (task) {
            const item = $("<article>").addClass("task");
            if (task.is_completed) {
                item.addClass("completed");
            }

            const heading = $("<div>").addClass("task-heading");
            $("<h3>").text(task.title).appendTo(heading);

            const completeButton = $("<button>")
                .addClass("secondary")
                .text(task.is_completed ? "Mark pending" : "Complete")
                .on("click", function () {
                    updateTask(task, !task.is_completed);
                });

            const deleteButton = $("<button>")
                .addClass("danger")
                .text("Delete")
                .on("click", function () {
                    deleteTask(task.id);
                });

            heading.append(completeButton, deleteButton);
            item.append(heading);
            $("<p>").text(task.description || "").appendTo(item);
            list.append(item);
        });
    }

    function updateTask(task, completed) {
        $.ajax({
            url: `${apiBase}/tasks/${task.id}`,
            method: "PUT",
            contentType: "application/json",
            data: JSON.stringify({
                title: task.title,
                description: task.description || "",
                is_completed: completed
            })
        })
        .done(loadTasks)
        .fail(function () {
            alert("Unable to update task.");
        });
    }

    function deleteTask(id) {
        if (!confirm("Delete this task?")) {
            return;
        }

        $.ajax({
            url: `${apiBase}/tasks/${id}`,
            method: "DELETE"
        })
        .done(loadTasks)
        .fail(function () {
            alert("Unable to delete task.");
        });
    }

    $("#taskForm").on("submit", function (event) {
        event.preventDefault();

        const title = $("#title").val().trim();
        const description = $("#description").val().trim();

        if (!title) {
            showMessage("Please enter a task title.", true);
            return;
        }

        $.ajax({
            url: `${apiBase}/tasks`,
            method: "POST",
            contentType: "application/json",
            data: JSON.stringify({ title, description })
        })
        .done(function () {
            $("#taskForm")[0].reset();
            showMessage("Task added successfully.");
            loadTasks();
        })
        .fail(function (xhr) {
            const message = xhr.responseJSON?.error || "Unable to add task.";
            showMessage(message, true);
        });
    });

    $("#refreshButton").on("click", loadTasks);

    loadTasks();
});
