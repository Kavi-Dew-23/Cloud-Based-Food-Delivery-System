var builder = WebApplication.CreateBuilder(args);

builder.Services.AddCors(options =>
{
    options.AddPolicy("AllowBlazor",
        policy => policy
            .WithOrigins("https://localhost:7007", "http://localhost:7007")
            .AllowAnyMethod()
            .AllowAnyHeader());
});

var app = builder.Build();

app.UseRouting();              
app.UseCors("AllowBlazor");    

app.MapGet("/order", () => "Order service is running!");

app.Run();

