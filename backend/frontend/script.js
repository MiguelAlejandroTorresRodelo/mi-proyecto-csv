document.getElementById("uploadForm").addEventListener("submit", async (e) => {
  e.preventDefault();
  const file = document.getElementById("csvFile").files[0];
  const formData = new FormData();
  formData.append("file", file);

  const res = await fetch("http://localhost:8000/upload-csv/", {
    method: "POST",
    body: formData
  });
  const data = await res.json();
  const taskId = data.task_id;

  const statusDiv = document.getElementById("status");
  statusDiv.innerText = "Task ID: " + taskId + " - esperando...";

  const evtSource = new EventSource(`http://localhost:8000/task-status/${taskId}`);
  evtSource.onmessage = function(event) {
    statusDiv.innerText = "Estado: " + event.data;
    if (event.data === "completed" || event.data === "error") {
      evtSource.close();
    }
  };
});
