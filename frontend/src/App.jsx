import { useState } from 'react'
import './App.css'

const events = [
  {
    id: 1,
    name: 'Sunburn Music Festival',
    category: 'Concert',
    venue: 'Bangalore Palace',
    date: '2027-01-15',
    price: 1499,
    seats: 100,
    emoji: '🎵',
  },
  {
    id: 2,
    name: 'Tech Innovation Summit',
    category: 'Conference',
    venue: 'BIEC, Bengaluru',
    date: '2027-01-20',
    price: 999,
    seats: 75,
    emoji: '💻',
  },
  {
    id: 3,
    name: 'Cricket Championship',
    category: 'Sports',
    venue: 'Chinnaswamy Stadium',
    date: '2027-02-05',
    price: 799,
    seats: 150,
    emoji: '🏏',
  },
  {
    id: 4,
    name: 'Broadway Theatre Night',
    category: 'Theatre',
    venue: 'Ranga Shankara',
    date: '2027-02-12',
    price: 599,
    seats: 50,
    emoji: '🎭',
  },
]

function App() {
  const [search, setSearch] = useState('')
  const [category, setCategory] = useState('All')
  const [selectedEvent, setSelectedEvent] = useState(null)
  const [tickets, setTickets] = useState(1)
  const [bookings, setBookings] = useState([])

  const filteredEvents = events.filter((event) => {
    const matchesSearch =
      event.name.toLowerCase().includes(search.toLowerCase()) ||
      event.venue.toLowerCase().includes(search.toLowerCase())

    const matchesCategory =
      category === 'All' || event.category === category

    return matchesSearch && matchesCategory
  })

  function bookTicket() {
    if (!selectedEvent || tickets < 1 || tickets > selectedEvent.seats) {
      return
    }

    setBookings([
      ...bookings,
      {
        id: Date.now(),
        event: selectedEvent.name,
        tickets,
        total: selectedEvent.price * tickets,
      },
    ])

    alert('Booking successful!')
    setSelectedEvent(null)
    setTickets(1)
  }

  return (
    <div className="app">
      <nav className="navbar">
        <div className="logo">🎟 EventEase</div>

        <div className="nav-links">
          <a href="#home">Home</a>
          <a href="#events">Explore Events</a>
          <a href="#bookings">My Bookings ({bookings.length})</a>
        </div>

        <a className="login-btn" href="#events">Explore Now</a>
      </nav>

      <section className="hero" id="home">
        <div className="hero-content">
          <p className="tagline">YOUR MOMENTS, YOUR MEMORIES</p>

          <h1>
            Discover Events.
            <br />
            <span>Book Your Experience.</span>
          </h1>

          <p className="hero-text">
            Find exciting concerts, sports, conferences and
            theatre events. Your next unforgettable experience
            starts here.
          </p>

          <a href="#events" className="explore-btn">
            Explore Events →
          </a>
        </div>

        <div className="hero-art">🎫</div>
      </section>

      <section className="events-section" id="events">
        <div className="section-heading">
          <div>
            <p className="tagline">FIND YOUR NEXT EXPERIENCE</p>
            <h2>Upcoming Events</h2>
          </div>
          <p>Choose an event and book your tickets.</p>
        </div>

        <input
          className="search"
          type="text"
          placeholder="Search events or venues..."
          value={search}
          onChange={(e) => setSearch(e.target.value)}
        />

        <div className="categories">
          {['All', 'Concert', 'Conference', 'Sports', 'Theatre'].map(
            (item) => (
              <button
                key={item}
                className={category === item ? 'active' : ''}
                onClick={() => setCategory(item)}
              >
                {item}
              </button>
            )
          )}
        </div>

        <div className="event-grid">
          {filteredEvents.map((event) => (
            <div className="event-card" key={event.id}>
              <div className="event-image">
                <span>{event.emoji}</span>
                <small>{event.category}</small>
              </div>

              <div className="event-details">
                <h3>{event.name}</h3>
                <p>📍 {event.venue}</p>
                <p>📅 {event.date}</p>
                <p>🎟 {event.seats} seats available</p>

                <div className="card-bottom">
                  <strong>₹{event.price}</strong>
                  <button
                    onClick={() => setSelectedEvent(event)}
                  >
                    Book Now
                  </button>
                </div>
              </div>
            </div>
          ))}
        </div>

        {filteredEvents.length === 0 && (
          <p className="empty">No matching events found.</p>
        )}
      </section>

      {selectedEvent && (
        <div className="modal">
          <div className="modal-content">
            <button
              className="close"
              onClick={() => setSelectedEvent(null)}
            >
              ✕
            </button>

            <h2>Book Your Tickets</h2>
            <h3>{selectedEvent.name}</h3>

            <p>Price per ticket: ₹{selectedEvent.price}</p>

            <label>Number of tickets</label>
            <input
              type="number"
              min="1"
              max={selectedEvent.seats}
              value={tickets}
              onChange={(e) =>
                setTickets(Math.max(1, Number(e.target.value)))
              }
            />

            <h3>Total: ₹{selectedEvent.price * tickets}</h3>

            <button
              className="confirm-btn"
              onClick={bookTicket}
              disabled={
                tickets < 1 || tickets > selectedEvent.seats
              }
            >
              Confirm Booking
            </button>
          </div>
        </div>
      )}

      <section className="bookings-section" id="bookings">
        <h2>My Bookings</h2>

        {bookings.length === 0 ? (
          <p>No bookings yet. Explore events and book your tickets!</p>
        ) : (
          bookings.map((booking) => (
            <div className="booking-item" key={booking.id}>
              <strong>{booking.event}</strong>
              <p>Tickets: {booking.tickets}</p>
              <p>Total: ₹{booking.total}</p>
            </div>
          ))
        )}
      </section>

      <footer>
        <h3>🎟 EventEase</h3>
        <p>Your destination for unforgettable experiences.</p>
        <p>© 2026 EventEase. All rights reserved.</p>
      </footer>
    </div>
  )
}

export default App
