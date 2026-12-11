import liffile
import tifffile as tiff
import numpy as np
import pyvista as pv

#chemin vers le fichier .lif (mettre ./ devant pour dire de chercher dans le dossier courant)
file_path = "./Project001_16.02.2026_qv30.lif"

#numero de la derniere image a ne pas traiter
slice_cut_index = 4

#index de image a traiter (l'indexation commence a 0)
i = 0

nom_volume = ["Volume de superposition", "bfp", "yfp", "gfp", "dic"]
selected_volume = np.array([True, True, True, True, True])
ts = [0, 0, 0]
copy = 1

def get_array_volume(frame_0, frame_1, frame_2):
    divided = np.count_nonzero(selected_volume[1:4] == True)
    if divided == 0:
        return np.zeros_like(frame_0)
    print(selected_volume)
    frame_new = np.where(((frame_0 > ts[0]) | ~selected_volume[1]) 
                         & ((frame_1 > ts[1]) | ~selected_volume[2]) 
                         & ((frame_2 > ts[2]) | ~selected_volume[3]), 1, 0)
    arra = np.where(selected_volume[1], frame_0, 0)
    arra += np.where(selected_volume[2], frame_1, 0)
    arra += np.where(selected_volume[3], frame_2, 0)
    frame_new = (arra * frame_new // divided).astype(np.uint8)
    return frame_new


def work_on_image(image):
    global copy, get_array_volume
    print("Working on the image...")
    frame_0 = np.array(image.frames(C=0))
    frame_1 = np.array(image.frames(C=1))
    frame_2 = np.array(image.frames(C=2))
    frame_3 = np.array(image.frames(C=3))
    
    # create a new frame
    new_frame = get_array_volume(frame_0, frame_1, frame_2)
    
    # save the image with the new frame as a tiff file  
    print(f"Saving the new image {copy} as a tiff file...")  
    new_image = new_image = np.concatenate((np.expand_dims(frame_0, axis=1),
                        np.expand_dims(frame_1, axis=1),
                        np.expand_dims(frame_2, axis=1),
                        np.expand_dims(frame_3, axis=1),
                        np.expand_dims(new_frame, axis=1)), axis=1)
    tiff.imwrite(f"./save_tiff_{copy}_{nom_volume[1]}_{ts[0]}_{nom_volume[2]}_{ts[1]}_{nom_volume[3]}_{ts[2]}.tif", 
                 new_image.reshape(-1, new_image.shape[2], new_image.shape[3]))
    copy+=1


def get_volume(frame, spacing, pl, cmap='Greys', opacity=10e-8):
    grid = pv.ImageData(dimensions=(frame.shape[2], frame.shape[1], frame.shape [0]),origin=(0, 0, 0), spacing=spacing)
    grid.point_data["values"] = np.transpose(frame, (2, 1, 0)).flatten(order="F")
    
    actor = pl.add_volume(
        grid,
        cmap=cmap,
        blending='composite',
        opacity_unit_distance=opacity)    
    
    return actor, grid
    

def display_image(image):
    # get data for display
    frame_0 = np.array(image.frames(C=0))[slice_cut_index:]
    frame_1 = np.array(image.frames(C=1))[slice_cut_index:]
    frame_2 = np.array(image.frames(C=2))[slice_cut_index:]
    frame_3 = np.array(image.frames(C=3))[slice_cut_index:]
    frame_new = np.where((frame_0 > ts[0]) & (frame_1 > ts[1]) & (frame_2 > ts[2]), (frame_0 + frame_1 + frame_2) // 3, 0)[slice_cut_index:]
    
    # get spacing values
    x = np.diff(image.coords.get('X'))[0]
    y = np.diff(image.coords.get('Y'))[0]
    z = np.diff(image.coords.get('Z'))[0]

    nom_volume = image.coords.get('C')
    nom_volume = np.concatenate((["Volume de superposition"], nom_volume))
    
    pl = pv.Plotter()
    
    actor_0, _ = get_volume(frame_0, (x, y, z), pl, cmap='winter',opacity=z * 0.5)
    actor_1, _ = get_volume(frame_1, (x, y, z), pl, cmap='Wistia', opacity=z)
    actor_2, _ = get_volume(frame_2, (x, y, z), pl, cmap='YlGn', opacity=z)
    actor_3, _ = get_volume(frame_3, (x, y, z), pl, cmap='Greys', opacity=z)
    actor_4, grid_4 = get_volume(frame_new, (x, y, z), pl, cmap='spring',opacity=z)
    
    actors = [actor_4, actor_0, actor_1, actor_2, actor_3]
    colors_text = ["white", "dodger_blue", "yellow", "lime", "white"]
    
    def make_toggle_callback(actor, index):
        def callback(flag):
            global selected_volume, ts, frame_new, get_array_volume
            # global selected_volume, ts, get_array_volume, grid_4
            selected_volume[index] = flag
            actor.SetVisibility(flag)
            frame_new = get_array_volume(frame_0, frame_1, frame_2)
            grid_4.point_data["values"][:] = np.transpose(frame_new, (2, 1, 0)).flatten(order="F")
            grid_4.point_data["values"].Modified()
            vol = grid_4.threshold(0.1).volume * 10e6 * 10e6 * 10e6
            pl.add_text(f"Volume de superposition : {vol:.2f} en µm³",
                        position="upper_right",  color="white", font_size=10,
                        name="volume")
            pl.render()
        return callback

    for i, act in enumerate(actors):
        pl.add_checkbox_button_widget(
            make_toggle_callback(act, i),
            value=True,
            position=(10, int(40 + i * 25)),
            size=20,
            border_size=1,
            color_on="white",
            color_off="gray"
        )
        pl.add_text(f"{nom_volume[i]}", position=(35, int(40 + i * 25)), font_size=10, color=colors_text[i])
        
    button_widget = [None]
    
    def make_reset_callback(state):
        # global image, button_widget
        work_on_image(image)
        if button_widget[0] is not None:
            button_widget[0].SetEnabled(False)
            button_widget[0].SetEnabled(True)
            
    button_widget[0] = pl.add_checkbox_button_widget(make_reset_callback, value=False, position=(10, 10), size=20, color_on="white", color_off="white")
    
    pl.add_text("Save as Tiff", position=(40, 10), font_size=10, color="white")
    
    def make_thereshold_callback(grid, index):
        def callback(value):
            global ts, frame_new, get_array_volume
            ts[index] = int(value)
            frame_new = get_array_volume(frame_0, frame_1, frame_2)
            grid.point_data["values"][:] = np.transpose(frame_new, (2, 1, 0)).flatten(order="F")
            grid.point_data["values"].Modified()
            vol = grid.threshold(0.1).volume * 10e6 * 10e6*10e6
            pl.add_text(f"Volume de superposition : {vol:.2f} en µm³",
                        position="upper_right",  color="white", font_size=10,
                        name="volume")
            pl.render()
            
        return callback
      
    pl.add_slider_widget(make_thereshold_callback(grid_4, 0), [0, 255], value=ts[0], color="dodger_blue", fmt="%0.0f", slider_width=0.02, pointa=(0.02, 0.9), pointb=(0.3, 0.9))
    pl.add_slider_widget(make_thereshold_callback(grid_4, 1), [0, 255], value=ts[1], color="yellow", fmt="%0.0f", slider_width=0.02, pointa=(0.02, 0.8), pointb=(0.3, 0.8))
    pl.add_slider_widget(make_thereshold_callback(grid_4, 2), [0, 255], value=ts[2], color="lime", fmt="%0.0f", slider_width=0.02, pointa=(0.02, 0.7), pointb=(0.3, 0.7))
    
    # pl.window_size = [600, 500]
    pl.remove_scalar_bar()
    pl.set_background("black")
    pl.show()

def main(path):
    project = liffile.LifFile(path)
    display_image(project.images[i])

if __name__ == "__main__":
    main(file_path)