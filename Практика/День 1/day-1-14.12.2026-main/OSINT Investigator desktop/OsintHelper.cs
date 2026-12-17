using System;
using System.Net.Http;
using System.Threading.Tasks;

namespace OsintHelper
{
    class Program
    {
        static async Task Main(string[] args)
        {
            if (args.Length == 0)
            {
                Console.WriteLine("Ошибка: передайте номер или домен.");
                return;
            }

            string target = args[0];
            Console.WriteLine($"C# Module: Начинаю сбор данных для {target}...");

            using HttpClient client = new HttpClient();
            client.DefaultRequestHeaders.Add("User-Agent", "Mozilla/5.0 (Windows NT 10.0; Win64; x64)");

            try
            {
                // Пример: запрос к открытому API (например, проверка домена)
                string url = $"https://api.hackertarget.com/hostsearch/?q={target}";
                string response = await client.GetStringAsync(url);

                Console.WriteLine("--- Результат C# модуля ---");
                Console.WriteLine(response);
            }
            catch (Exception ex)
            {
                Console.WriteLine($"Ошибка C# модуля: {ex.Message}");
            }
        }
    }
}