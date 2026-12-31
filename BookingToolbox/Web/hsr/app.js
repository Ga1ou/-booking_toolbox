/* The phone page: fills the two screens and remembers the last choice on this phone.
   Which days can be booked and what the cheat sheet says comes from booking.js; the stations
   and the times come from data.js. Nothing is sent anywhere, and there is no box for an ID
   number, a phone or an e-mail: the page only shows what to choose and a link for the person to tap. */
(function () {
  "use strict";

  var data = self.TICKET_DATA;
  var Booking = self.Booking;

  var CHOICE_KEY = "hsr_ticket.choice";  // localStorage: the stations, weekday, time, tickets
  var DAY_KEY = "hsr_ticket.day";        // sessionStorage: the exact day, for this visit only
  var SHEET = "#sheet";                  // the address ends with this while the cheat sheet shows
  var CIRCLED = "①②③④⑤⑥";

  function byId(id) {
    return document.getElementById(id);
  }

  var formView = byId("form-view");
  var sheetView = byId("sheet-view");
  var fromBox = byId("from");
  var toBox = byId("to");
  var dayBox = byId("day");
  var timeBox = byId("time");
  var ticketsBox = byId("tickets");
  var problemLine = byId("problem");
  var steps = byId("steps");
  var action = byId("action");
  var said = byId("said");

  var firstDay = null;       // the first day in the date box, to notice when midnight has passed
  var cameFromForm = false;  // whether "back" can simply go one page back

  function element(tag, className, text) {
    var made = document.createElement(tag);
    if (className) {
      made.className = className;
    }
    if (text !== undefined) {
      made.textContent = text;
    }
    return made;
  }

  function option(value, text) {
    var made = element("option", "", text);
    made.value = value;
    return made;
  }

  // ---- What the phone remembers ----------------------------------------------------
  // A browser in private mode may refuse to store anything; the page then starts from
  // the defaults each time.

  function readStored(storageName, key) {
    try {
      return window[storageName].getItem(key);
    } catch (error) {
      return null;
    }
  }

  function store(storageName, key, value) {
    try {
      window[storageName].setItem(key, value);
    } catch (error) {
      // Nothing to do: the choice is just not remembered.
    }
  }

  function isWholeNumber(value, lowest, highest) {
    return typeof value === "number" && Math.floor(value) === value && value >= lowest && value <= highest;
  }

  /* The last choice on this phone; anything missing or no longer valid falls back to the default. */
  function savedChoice() {
    var choice = {};
    Object.keys(data.defaults).forEach(function (key) {
      choice[key] = data.defaults[key];
    });
    var saved = null;
    try {
      saved = JSON.parse(readStored("localStorage", CHOICE_KEY) || "null");
    } catch (error) {
      saved = null;
    }
    if (saved && typeof saved === "object") {
      ["startStation", "endStation"].forEach(function (key) {
        if (data.stations.indexOf(saved[key]) !== -1) {
          choice[key] = saved[key];
        }
      });
      if (isWholeNumber(saved.rideWeekday, 0, 6)) {
        choice.rideWeekday = saved.rideWeekday;
      }
      if (data.times.indexOf(saved.departureTime) !== -1) {
        choice.departureTime = saved.departureTime;
      }
      if (isWholeNumber(saved.tickets, 1, data.maxTickets)) {
        choice.tickets = saved.tickets;
      }
    }
    return choice;
  }

  /* What the boxes on the first screen say now. */
  function choiceOnScreen() {
    return {
      startStation: fromBox.value,
      endStation: toBox.value,
      rideWeekday: Booking.weekday(Booking.fromIso(dayBox.value)),
      departureTime: timeBox.value,
      tickets: Number(ticketsBox.value)
    };
  }

  // ---- Screen 1: the choices --------------------------------------------------------

  /* Fill the date box from today on. Keeps the chosen day when it can still be chosen. */
  function showDays(wantedIso, weekday) {
    var first = Booking.today();
    var days = Booking.bookableDays(first, data.daysAhead);
    var values = days.map(Booking.isoDate);
    firstDay = values[0];
    dayBox.textContent = "";
    days.forEach(function (day, index) {
      dayBox.appendChild(option(values[index], Booking.dayText(day)));
    });
    dayBox.value = values.indexOf(wantedIso) !== -1 ? wantedIso
      : Booking.isoDate(Booking.nextRideDay(first, weekday));
  }

  /* A page left open overnight still lists yesterday: fill the date box again. */
  function refreshDays() {
    if (firstDay !== Booking.isoDate(Booking.today())) {
      showDays(dayBox.value, Booking.weekday(Booking.fromIso(dayBox.value)));
    }
  }

  function showProblem(text) {
    problemLine.textContent = text;
    problemLine.hidden = !text;
  }

  function showForm() {
    var choice = savedChoice();
    var count;
    byId("count").textContent = "共 " + data.stations.length + " 個車站";
    byId("days-note").textContent = "可以訂今天和之後 " + data.daysAhead + " 天";
    data.stations.forEach(function (station) {
      fromBox.appendChild(option(station, station));
      toBox.appendChild(option(station, station));
    });
    fromBox.value = choice.startStation;
    toBox.value = choice.endStation;
    data.times.forEach(function (time) {
      timeBox.appendChild(option(time, time));
    });
    timeBox.value = choice.departureTime;
    for (count = 1; count <= data.maxTickets; count += 1) {
      ticketsBox.appendChild(option(String(count), count + " 張"));
    }
    ticketsBox.value = String(choice.tickets);
    showDays(readStored("sessionStorage", DAY_KEY), choice.rideWeekday);
  }

  // ---- Screen 2: the cheat sheet -------------------------------------------------------

  function showSheet() {
    var choice = choiceOnScreen();
    var sheet = Booking.cheatSheet(choice, Booking.fromIso(dayBox.value), data.bookingUrl);

    // The route on one line, the day, the time and the tickets on the next.
    var heading = byId("sheet-title");
    heading.textContent = "";
    heading.appendChild(element("strong", "", sheet.route));
    heading.appendChild(element("span", "", sheet.when));

    steps.textContent = "";
    sheet.steps.forEach(function (step, index) {
      var title = element("h2", "step");
      title.appendChild(element("span", "", CIRCLED.charAt(index)));
      title.appendChild(element("span", "", step.title));
      steps.appendChild(title);
      if (!step.lines.length && !step.note) {
        return;
      }
      var card = element("section", "card");
      if (step.lines.length) {
        var lines = element("div", "lines");
        step.lines.forEach(function (line) {
          lines.appendChild(element("span", "name", line.name));
          lines.appendChild(element("span", "value", line.value));
          lines.appendChild(element("span"));
        });
        card.appendChild(lines);
      }
      if (step.note) {
        card.appendChild(element("p", "note", step.note));
      }
      steps.appendChild(card);
    });

    // The site's page opens in a new tab, so the sheet stays here.
    action.textContent = sheet.action.label;
    action.href = sheet.action.href;
    action.target = "_blank";
    action.rel = "noopener noreferrer";
  }

  // ---- Which screen shows -------------------------------------------------------------
  // The cheat sheet has its own address (…#sheet), so the phone's back button returns to
  // the choices, and reloading the page keeps the sheet.

  function showScreen() {
    var onSheet = location.hash === SHEET;
    if (onSheet && Booking.problem(choiceOnScreen())) {
      // Opened straight on the sheet with a choice that cannot be used: show the choices instead.
      history.replaceState(null, "", location.pathname + location.search);
      onSheet = false;
    }
    if (onSheet) {
      showSheet();
    }
    formView.hidden = onSheet;
    sheetView.hidden = !onSheet;
    document.title = onSheet ? "訂票小抄｜高鐵訂票小幫手" : "高鐵訂票小幫手";
    window.scrollTo(0, 0);
    (onSheet ? sheetView : formView).querySelector("h1").focus({ preventScroll: true });
  }

  [fromBox, toBox].forEach(function (box) {
    box.addEventListener("change", function () {
      showProblem("");
    });
  });

  byId("swap").addEventListener("click", function () {
    var start = fromBox.value;
    fromBox.value = toBox.value;
    toBox.value = start;
    showProblem("");
    said.textContent = "已對調：" + fromBox.value + " 到 " + toBox.value;
  });

  byId("next").addEventListener("click", function () {
    refreshDays();
    var choice = choiceOnScreen();
    var problem = Booking.problem(choice);
    showProblem(problem);
    if (problem) {
      problemLine.scrollIntoView({ block: "center" });
      return;
    }
    store("localStorage", CHOICE_KEY, JSON.stringify(choice));
    store("sessionStorage", DAY_KEY, dayBox.value);
    cameFromForm = true;
    location.hash = SHEET;
  });

  byId("back").addEventListener("click", function () {
    if (cameFromForm) {
      history.back();
    } else {
      // The page was opened straight on the sheet: there is no earlier page to go back to.
      history.replaceState(null, "", location.pathname + location.search);
      showScreen();
    }
  });

  window.addEventListener("hashchange", showScreen);
  document.addEventListener("visibilitychange", function () {
    if (!document.hidden && location.hash !== SHEET) {
      refreshDays();
    }
  });

  showForm();
  showScreen();
})();
