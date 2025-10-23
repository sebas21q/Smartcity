const API_BASE_URL = "http://127.0.0.1:8000";

const eventForm = document.getElementById("event-form");
const entryForm = document.getElementById("entry-form");
const eventsContainer = document.getElementById("events-list");
const eventsSelect = document.getElementById("entry-event");
const activityFeed = document.getElementById("activity-feed");

const formatDate = (value) => {
  const date = new Date(value);
  return date.toLocaleString("es-ES", {
    dateStyle: "medium",
    timeStyle: "short",
  });
};

const renderEvents = (events) => {
  eventsContainer.innerHTML = "";
  eventsSelect.innerHTML = "";

  if (!events.length) {
    eventsContainer.innerHTML = "<p>No hay eventos registrados.</p>";
    const option = document.createElement("option");
    option.value = "";
    option.textContent = "No hay eventos";
    eventsSelect.appendChild(option);
    eventsSelect.disabled = true;
    return;
  }

  eventsSelect.disabled = false;

  events.forEach((event) => {
    const totalEntries = event.entries.length;
    const progress = Math.min((totalEntries / event.capacity) * 100, 100);

    const card = document.createElement("article");
    card.className = "event-card";
    card.innerHTML = `
      <h3>${event.name}</h3>
      <div class="event-meta">
        <span><strong>Ubicación:</strong> ${event.location}</span><br />
        <span><strong>Inicio:</strong> ${formatDate(event.start_time)}</span>
      </div>
      <p><strong>Aforo:</strong> ${totalEntries} / ${event.capacity}</p>
      <div class="progress">
        <span style="width: ${progress}%"></span>
      </div>
    `;

    eventsContainer.appendChild(card);

    const option = document.createElement("option");
    option.value = event.id;
    option.textContent = `${event.name} - ${formatDate(event.start_time)}`;
    eventsSelect.appendChild(option);
  });
};

const fetchEvents = async () => {
  try {
    const response = await fetch(`${API_BASE_URL}/events`);
    if (!response.ok) throw new Error("No se pudieron cargar los eventos");
    const data = await response.json();
    renderEvents(data);
  } catch (error) {
    console.error(error);
  }
};

const appendActivity = (message) => {
  const item = document.createElement("li");
  item.textContent = message;
  activityFeed.prepend(item);

  while (activityFeed.children.length > 30) {
    activityFeed.removeChild(activityFeed.lastChild);
  }
};

const subscribeToStream = () => {
  const eventSource = new EventSource(`${API_BASE_URL}/events/stream`);
  eventSource.onmessage = (event) => {
    if (!event.data) return;
    const payload = JSON.parse(event.data);
    if (payload.type === "entry_registered") {
      appendActivity(
        `${payload.timestamp} - ${payload.attendee_name} ingresó al evento ${payload.event_id} (Ticket ${payload.ticket_id}). Aforo: ${payload.total_entries}/${payload.capacity}`
      );
      fetchEvents();
    }
  };

  eventSource.onerror = () => {
    appendActivity("Conexión perdida con el servidor, reintentando...");
    eventSource.close();
    setTimeout(subscribeToStream, 5000);
  };
};

const serializeForm = (form) => Object.fromEntries(new FormData(form));

const toISODate = (datetimeLocalValue) => {
  const date = new Date(datetimeLocalValue);
  return date.toISOString();
};

eventForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  const formData = serializeForm(event.target);
  const payload = {
    name: formData["event-name"],
    location: formData["event-location"],
    start_time: toISODate(formData["event-start"]),
    capacity: Number(formData["event-capacity"]),
  };

  try {
    const response = await fetch(`${API_BASE_URL}/events`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });

    if (!response.ok) throw new Error("No se pudo crear el evento");

    event.target.reset();
    fetchEvents();
    appendActivity(`Nuevo evento registrado: ${payload.name}`);
  } catch (error) {
    appendActivity(error.message);
  }
});

entryForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  const formData = serializeForm(event.target);
  const eventId = formData["entry-event"];

  const payload = {
    attendee_name: formData["entry-name"],
    ticket_id: formData["entry-ticket"],
  };

  try {
    const response = await fetch(`${API_BASE_URL}/events/${eventId}/entries`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });

    if (!response.ok) {
      const errorBody = await response.json();
      throw new Error(errorBody.detail || "No se pudo registrar la entrada");
    }

    event.target.reset();
  } catch (error) {
    appendActivity(error.message);
  }
});

fetchEvents();
subscribeToStream();
