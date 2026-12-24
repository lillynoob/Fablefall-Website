import { useEffect, useState } from 'react'

function Notification({ notification, setNotification }) {
    const [visible, setVisible] = useState(false)

    useEffect(() => {
        if (!notification) {
            setVisible(false)
            return
        }

        setVisible(true)

        const fadeTimer = setTimeout(() => {
            setVisible(false)
        }, 2500)

        const removeTimer = setTimeout(() => {
            setNotification(null)
        }, 3000)

        return () => {
            clearTimeout(fadeTimer)
            clearTimeout(removeTimer)
        }
    }, [notification, setNotification])

    if (!notification) return null

    return (
        <div className={`notification ${notification.type} ${visible ? "show" : "hide"}`}>
            <h3>{notification.title}</h3>
            <p>{notification.message}</p>
        </div>
    )
}

export default Notification