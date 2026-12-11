import { useCallback, useEffect, useState } from 'react'
import { api, routes } from './api'

export function useTags() {
  const [tags, setTags] = useState([])

  const reload = useCallback(async () => {
    try {
      setTags(await api(`${routes.tags}/?limit=500`))
    } catch {
      setTags([])
    }
  }, [])

  useEffect(() => {
    reload()
  }, [reload])

  return { tags, reload }
}