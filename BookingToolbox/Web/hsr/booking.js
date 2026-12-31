/* The rules of the phone page: which days can be booked, and what the cheat sheet says.

   These are the rules of book_hsr.py, written again in JavaScript because a phone
   cannot run the Python script. tests/test_web_page.py runs this file with Node and
   compares its answers with the Python script, so the two cannot drift apart unnoticed.

   A "day" is a Date at noon, local time. */
(function (root, factory) {
  "use strict";
  if (typeof module === "object" && module.exports) {
    module.exports = factory();
  } else {
    root.Booking = factory();
  }
})(typeof self !== "undefined" ? self : this, function () {
  "use strict";

  var WEEKDAYS = ["週一", "週二", "週三", "週四", "週五", "週六", "週日"];  // Monday first, as in Python

  function pad(number) {
    return (number < 10 ? "0" : "") + number;
  }

  // ---- Days ------------------------------------------------------------------------

  function atNoon(year, month, dayOfMonth) {
    return new Date(year, month, dayOfMonth, 12, 0, 0, 0);
  }

  function today() {
    var now = new Date();
    return atNoon(now.getFullYear(), now.getMonth(), now.getDate());
  }

  function addDays(day, count) {
    return atNoon(day.getFullYear(), day.getMonth(), day.getDate() + count);
  }

  /* Monday is 0 and Sunday is 6, the way Python counts. */
  function weekday(day) {
    return (day.getDay() + 6) % 7;
  }

  function isoDate(day) {
    return day.getFullYear() + "-" + pad(day.getMonth() + 1) + "-" + pad(day.getDate());
  }

  /* "2027-01-02" as a day, or null when the text is not a real date. */
  function fromIso(text) {
    var found = /^(\d{4})-(\d{2})-(\d{2})$/.exec(text || "");
    if (!found) {
      return null;
    }
    var day = atNoon(Number(found[1]), Number(found[2]) - 1, Number(found[3]));
    return isoDate(day) === text ? day : null;
  }

  /* 01/02（週六） */
  function dayText(day) {
    return pad(day.getMonth() + 1) + "/" + pad(day.getDate()) + "（" + WEEKDAYS[weekday(day)] + "）";
  }

  /* Every day the site sells tickets for on the given day, earliest first: that day and daysAhead more. */
  function bookableDays(first, daysAhead) {
    var days = [];
    for (var offset = 0; offset <= daysAhead; offset += 1) {
      days.push(addDays(first, offset));
    }
    return days;
  }

  /* The nearest day of the wanted weekday, the given day included. */
  function nextRideDay(first, wantedWeekday) {
    return addDays(first, (wantedWeekday - weekday(first) + 7) % 7);
  }

  // ---- The choice -----------------------------------------------------------------------
  // choice: startStation, endStation (names), departureTime ("HH:MM"), tickets.

  /* What is wrong with the choice, as a sentence for the person, or "" when it can be used. */
  function problem(choice) {
    if (choice.startStation === choice.endStation) {
      return "出發站和抵達站不能一樣。";
    }
    return "";
  }

  /* What to choose on the first page of the site, top to bottom. */
  function whatToChoose(choice, rideDay) {
    return [
      { name: "出發站", value: choice.startStation },
      { name: "抵達站", value: choice.endStation },
      { name: "去程日期", value: dayText(rideDay) },
      { name: "去程時間", value: choice.departureTime },
      { name: "全票", value: choice.tickets + " 張" }
    ];
  }

  /* The cheat sheet: the heading, the button that opens the site's booking page, and the steps. */
  function cheatSheet(choice, rideDay, bookingUrl) {
    return {
      route: choice.startStation + " → " + choice.endStation,
      when: dayText(rideDay) + "　" + choice.departureTime + " 之後　全票 " + choice.tickets + " 張",
      action: { label: "打開高鐵訂票頁", href: bookingUrl },
      steps: [
        { title: "按最下面的「打開高鐵訂票頁」", lines: [],
          note: "訂票頁會開在新的分頁。要再看小抄，切回這一頁。" },
        { title: "在高鐵網頁上選這些", lines: whatToChoose(choice, rideDay), note: "" },
        { title: "照圖片輸入驗證碼，按「開始查詢」", lines: [], note: "" },
        { title: "選 " + choice.departureTime + " 之後要搭的車次，按「確認車次」", lines: [], note: "" },
        { title: "填取票人資料", lines: [],
          note: "身分證字號、手機號碼、Email 請直接在高鐵網頁上輸入。這個網頁不存這些資料。" },
        { title: "檢查車次和票價，勾同意，按「完成訂位」", lines: [], note: "" }
      ]
    };
  }

  return {
    WEEKDAYS: WEEKDAYS,
    today: today,
    addDays: addDays,
    weekday: weekday,
    isoDate: isoDate,
    fromIso: fromIso,
    dayText: dayText,
    bookableDays: bookableDays,
    nextRideDay: nextRideDay,
    problem: problem,
    whatToChoose: whatToChoose,
    cheatSheet: cheatSheet
  };
});
