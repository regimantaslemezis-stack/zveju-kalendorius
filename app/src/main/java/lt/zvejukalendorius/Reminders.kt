package lt.zvejukalendorius

import android.app.AlarmManager
import android.app.NotificationChannel
import android.app.NotificationManager
import android.app.PendingIntent
import android.content.BroadcastReceiver
import android.content.Context
import android.content.Intent
import android.os.Build
import androidx.core.app.NotificationCompat
import androidx.core.app.NotificationManagerCompat
import org.json.JSONArray
import java.util.Calendar

/**
 * Vietiniai priminimai (bilieto galiojimas, draudimu pradzia/pabaiga).
 * JS puse (index.html) apskaiciuoja ivykius ir perduoda per
 * AndroidApp.syncReminders(json): [{id,date:"YYYY-MM-DD",title,body}].
 * Cia jie issaugomi SharedPreferences ir suplanuojamas artimiausias
 * vakaro (19:00) zadedintuvas. Jokio serverio ir paskyru.
 */
object ReminderScheduler {
    const val PREFS = "zveju-reminders"
    const val KEY_EVENTS = "events"
    const val KEY_NOTIFIED = "notified"
    const val CHANNEL_ID = "zveju-reminders"
    private const val REQUEST_CODE = 7101

    fun saveAndSchedule(context: Context, json: String) {
        context.getSharedPreferences(PREFS, Context.MODE_PRIVATE)
            .edit().putString(KEY_EVENTS, json).apply()
        scheduleNext(context)
    }

    private fun events(context: Context): JSONArray {
        val raw = context.getSharedPreferences(PREFS, Context.MODE_PRIVATE)
            .getString(KEY_EVENTS, "[]") ?: "[]"
        return try { JSONArray(raw) } catch (e: Exception) { JSONArray() }
    }

    private fun notified(context: Context): MutableSet<String> {
        val raw = context.getSharedPreferences(PREFS, Context.MODE_PRIVATE)
            .getString(KEY_NOTIFIED, "") ?: ""
        return if (raw.isEmpty()) mutableSetOf() else raw.split("\n").toMutableSet()
    }

    private fun todayString(): String {
        val c = Calendar.getInstance()
        return "%04d-%02d-%02d".format(
            c.get(Calendar.YEAR), c.get(Calendar.MONTH) + 1, c.get(Calendar.DAY_OF_MONTH)
        )
    }

    /** Suplanuoja zadedintuva artimiausiam dar neissiustam priminimui. */
    fun scheduleNext(context: Context) {
        val ev = events(context)
        val done = notified(context)
        val today = todayString()
        var nextDate: String? = null
        for (i in 0 until ev.length()) {
            val e = ev.optJSONObject(i) ?: continue
            val id = e.optString("id")
            val date = e.optString("date")
            if (id in done || date.isEmpty()) continue
            if (nextDate == null || date < nextDate) nextDate = date
        }
        val alarm = context.getSystemService(Context.ALARM_SERVICE) as AlarmManager
        val pi = pendingIntent(context)
        if (nextDate == null) {
            alarm.cancel(pi)
            return
        }
        val triggerAt: Long = if (nextDate <= today) {
            // Terminas jau siandien (ar praejo, kol telefonas buvo isjungtas):
            // jei dar ne vakaras - siusti 19:00, jei jau po - netrukus.
            val evening = Calendar.getInstance().apply {
                set(Calendar.HOUR_OF_DAY, 19); set(Calendar.MINUTE, 0)
                set(Calendar.SECOND, 0); set(Calendar.MILLISECOND, 0)
            }
            if (System.currentTimeMillis() < evening.timeInMillis) evening.timeInMillis
            else System.currentTimeMillis() + 5_000
        } else {
            val parts = nextDate.split("-").map { it.toInt() }
            Calendar.getInstance().apply {
                set(parts[0], parts[1] - 1, parts[2], 19, 0, 0)
                set(Calendar.MILLISECOND, 0)
            }.timeInMillis
        }
        // Netikslus zadedintuvas: nereikia SCHEDULE_EXACT_ALARM leidimo,
        // priminimui vakare keliu minuciu paklaida nesvarbi.
        alarm.setAndAllowWhileIdle(AlarmManager.RTC_WAKEUP, triggerAt, pi)
    }

    private fun pendingIntent(context: Context): PendingIntent {
        val intent = Intent(context, ReminderReceiver::class.java)
        return PendingIntent.getBroadcast(
            context, REQUEST_CODE, intent,
            PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE
        )
    }

    fun ensureChannel(context: Context) {
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
            val nm = context.getSystemService(NotificationManager::class.java)
            if (nm.getNotificationChannel(CHANNEL_ID) == null) {
                nm.createNotificationChannel(
                    NotificationChannel(
                        CHANNEL_ID,
                        "Žvejų kalendorius",
                        NotificationManager.IMPORTANCE_DEFAULT
                    )
                )
            }
        }
    }

    /** Issiuncia visus siandien (ar anksciau) terminuotus priminimus. */
    fun deliverDue(context: Context) {
        ensureChannel(context)
        val ev = events(context)
        val done = notified(context)
        val today = todayString()
        val openIntent = Intent(context, MainActivity::class.java).apply {
            flags = Intent.FLAG_ACTIVITY_NEW_TASK or Intent.FLAG_ACTIVITY_CLEAR_TOP
        }
        for (i in 0 until ev.length()) {
            val e = ev.optJSONObject(i) ?: continue
            val id = e.optString("id")
            val date = e.optString("date")
            if (id in done || date.isEmpty() || date > today) continue
            val pi = PendingIntent.getActivity(
                context, id.hashCode(), openIntent,
                PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE
            )
            val notification = NotificationCompat.Builder(context, CHANNEL_ID)
                .setSmallIcon(R.mipmap.ic_launcher)
                .setContentTitle(e.optString("title", "Žvejų kalendorius"))
                .setContentText(e.optString("body"))
                .setStyle(NotificationCompat.BigTextStyle().bigText(e.optString("body")))
                .setContentIntent(pi)
                .setAutoCancel(true)
                .build()
            try {
                NotificationManagerCompat.from(context).notify(id.hashCode(), notification)
            } catch (ex: SecurityException) {
                // Nera POST_NOTIFICATIONS leidimo - priminimas praleidziamas,
                // bet zymimas issiustu, kad nebandytu be galo.
            }
            done.add(id)
        }
        context.getSharedPreferences(PREFS, Context.MODE_PRIVATE)
            .edit().putString(KEY_NOTIFIED, done.joinToString("\n")).apply()
        scheduleNext(context)
    }
}

class ReminderReceiver : BroadcastReceiver() {
    override fun onReceive(context: Context, intent: Intent?) {
        ReminderScheduler.deliverDue(context)
    }
}

/** Po telefono perkrovimo zadedintuvai dingsta - suplanuojame is naujo. */
class BootReceiver : BroadcastReceiver() {
    override fun onReceive(context: Context, intent: Intent?) {
        if (intent?.action == Intent.ACTION_BOOT_COMPLETED) {
            ReminderScheduler.scheduleNext(context)
        }
    }
}
