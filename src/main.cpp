#define SDL_MAIN_USE_CALLBACKS 1
#include <SDL3/SDL.h>
#include <SDL3/SDL_main.h>

struct AppState
{
    SDL_Window* window = nullptr;
    SDL_Renderer* renderer = nullptr;
};

SDL_AppResult SDL_AppInit(void** appstate, int argc, char* argv[])
{
    if (!SDL_Init(SDL_INIT_VIDEO))
    {
        SDL_Log("Couldn't initialize SDL: %s", SDL_GetError());
        return SDL_APP_FAILURE;
    }

    auto* state = new AppState();

    if (!SDL_CreateWindowAndRenderer("SDL3 Cross Template", 800, 600, SDL_WINDOW_RESIZABLE, &state->window, &state->renderer))
    {
        SDL_Log("Couldn't create window/renderer: %s", SDL_GetError());
        delete state;
        return SDL_APP_FAILURE;
    }

    SDL_SetRenderVSync(state->renderer, 1);
    SDL_SetRenderLogicalPresentation(state->renderer, 800, 600, SDL_LOGICAL_PRESENTATION_LETTERBOX);

    *appstate = state;
    return SDL_APP_CONTINUE;
}

SDL_AppResult SDL_AppEvent(void* appstate, SDL_Event* event)
{
    if (event->type == SDL_EVENT_QUIT)
        return SDL_APP_SUCCESS;

    return SDL_APP_CONTINUE;
}

SDL_AppResult SDL_AppIterate(void* appstate)
{
    auto* state = static_cast<AppState*>(appstate);

    SDL_SetRenderDrawColor(state->renderer, 45, 50, 60, 255);
    SDL_RenderClear(state->renderer);

    SDL_FRect rect = { 350.0f, 250.0f, 100.0f, 100.0f };
    SDL_SetRenderDrawColor(state->renderer, 230, 90, 90, 255);
    SDL_RenderFillRect(state->renderer, &rect);

    SDL_RenderPresent(state->renderer);
    return SDL_APP_CONTINUE;
}

void SDL_AppQuit(void* appstate, SDL_AppResult result)
{
    if (appstate != nullptr)
    {
        auto* state = static_cast<AppState*>(appstate);
        SDL_DestroyRenderer(state->renderer);
        SDL_DestroyWindow(state->window);
        delete state;
    }
}
