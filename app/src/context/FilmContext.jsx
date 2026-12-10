import {
  createContext,
  useContext,
  useEffect,
  useState,
} from 'react'

const FilmContext = createContext()

// Tugas 3: data diambil dari API FastAPI + PostgreSQL, tidak lagi dari localStorage
const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'

// Mengubah isi "detail" dari respons error FastAPI menjadi kalimat
function pesanDariDetail(detail) {
  if (Array.isArray(detail)) {
    return detail.map((d) => `${d.loc[d.loc.length - 1]}: ${d.msg}`).join(', ')
  }
  return detail
}

export function FilmProvider({ children }) {
  const [film, setFilm] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  // GET /item saat halaman pertama kali dibuka
  useEffect(() => {
    async function ambilDataFilm() {
      try {
        const response = await fetch(`${API_URL}/item`)

        if (!response.ok) {
          throw new Error('Gagal mengambil data film dari API')
        }

        setFilm(await response.json())
        setError('')
      } catch (err) {
        setError(
          err.message === 'Failed to fetch'
            ? 'Tidak bisa terhubung ke API. Pastikan server FastAPI berjalan.'
            : err.message
        )
      } finally {
        setLoading(false)
      }
    }

    ambilDataFilm()
  }, [])

  // POST /item: simpan ke basis data, lalu tambahkan hasilnya ke state
  async function tambahFilm(filmBaru) {
    const response = await fetch(`${API_URL}/item`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(filmBaru),
    })
    const isi = await response.json()

    if (!response.ok) {
      throw new Error(pesanDariDetail(isi.detail) || 'Gagal menambahkan film')
    }

    setFilm((filmSebelumnya) => [...filmSebelumnya, isi])
  }

  // DELETE /item/{id}: hapus di basis data, lalu hapus dari state
  async function hapusFilm(id) {
    const response = await fetch(`${API_URL}/item/${id}`, { method: 'DELETE' })

    if (!response.ok && response.status !== 404) {
      throw new Error('Gagal menghapus film')
    }

    setFilm((filmSebelumnya) =>
      filmSebelumnya.filter((item) => item.id !== Number(id))
    )
  }

  return (
    <FilmContext.Provider
      value={{
        film,
        tambahFilm,
        hapusFilm,
        loading,
        error,
      }}
    >
      {children}
    </FilmContext.Provider>
  )
}

export function useFilm() {
  return useContext(FilmContext)
}