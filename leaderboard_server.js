const express = require("express");
const mysql = require("mysql2");
const cors = require("cors");

const app = express();
app.use(cors());

const db = mysql.createConnection({
  host: "localhost",  //anya
  user: "root",       //anya 
  password: "your_password",  //anya
  database: "your_db"      //anya
});

// API route for leaderboard
app.get("/leaderboard", (req, res) => {
  const query = `
    SELECT uid, name, elo_rating, is_online
    FROM users
    ORDER BY elo_rating DESC
  `;

  db.query(query, (err, results) => {
    if (err) {
      console.error(err);
      return res.status(500).send("Server error");
    }
    res.json(results);
  });
});

app.listen(3000, () => {
  console.log("Server running on port 3000");
});