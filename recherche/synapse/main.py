import liffile
import tifffile as tiff
import numpy as np
import itk
import vtk
import matplotlib.pyplot as plt

file_path = "C:/Users/elisabeth/uqam/marin/Project001_16.02.2026_qv30.lif"
boolSave = False
boolShow = True

ts = [th_1, th_2, th_3] = [0, 0, 0]
slice_cut_index = 0

def get_volume(frame, spacing, color=(1.0, 1.0, 1.0), opacity=0.8):
    frame = (frame * ( 255 / frame.max())).astype(np.uint8)
    itk_image = itk.image_view_from_array(frame)
    vtk_image = itk.vtk_image_from_image(itk_image)
    vtk_image.SetSpacing(spacing)
    vtk_image.SetOrigin((0, 0, 0))
    # print(vtk_image_0.GetDimensions())
    
    ## volume properties
    opacity_transfer_function = vtk.vtkPiecewiseFunction()
    opacity_transfer_function.AddPoint(0.0, 0.0)
    opacity_transfer_function.AddPoint(200.0, opacity)
    color_transfer_function = vtk.vtkColorTransferFunction()
    color_transfer_function.AddRGBPoint(0.0, color[0], color[1], color[2])
    color_transfer_function.AddRGBPoint(255.0, color[0], color[1], color[2])
    volume_property = vtk.vtkVolumeProperty()
    volume_property.SetColor(color_transfer_function)
    volume_property.SetScalarOpacity(opacity_transfer_function)
    volume_property.SetScalarOpacityUnitDistance(10e-7);
    
    volMap = vtk.vtkSmartVolumeMapper()
    vol = vtk.vtkVolume()
    volMap.SetBlendModeToComposite()
    vol.SetMapper(volMap)
    vol.SetProperty(volume_property)
    vol.SetVisibility(True)
    volMap.SetInputData(vtk_image)
    
    return [vol, volume_property, opacity_transfer_function, color_transfer_function]


def display_image(image, frame):
    # get data for display
    frame_0 = np.array(image.frames(C=0))[slice_cut_index:]
    frame_1 = np.array(image.frames(C=1))[slice_cut_index:]
    frame_2 = np.array(image.frames(C=2))[slice_cut_index:]
    frame_3 = np.array(image.frames(C=3))[slice_cut_index:]
    frame_new = frame[slice_cut_index:]
    
    x = np.diff(image.coords.get('X'))[0]
    y = np.diff(image.coords.get('Y'))[0]
    z = np.diff(image.coords.get('Z'))[0]
    
    vol0 = get_volume(frame_0, (x, y, z), color=(.0, 1.0, 1.0), opacity=1.0)
    vol1 = get_volume(frame_1, (x, y, z), color=(1., 1.0, 0.0), opacity=0.4)
    vol2 = get_volume(frame_2, (x, y, z), color=(0., 1., .0), opacity=0.3)
    vol3 = get_volume(frame_3, (x, y, z), color=(1.0, 1.0, 1.0), opacity=0.4)
    vol4 = get_volume(frame_new, (x, y, z), color=(1., .0, 0.), opacity=0.5)
    
    renderer = vtk.vtkRenderer()
    renderer.AddVolume(vol0[0])
    renderer.AddVolume(vol1[0])
    renderer.AddVolume(vol2[0])
    renderer.AddVolume(vol3[0])
    renderer.AddVolume(vol4[0])
    
    vol3[0].SetVisibility(False)
    
    renderWindow = vtk.vtkRenderWindow()
    renderWindow.AddRenderer(renderer)
    renderWindowInteractor = vtk.vtkRenderWindowInteractor()
    renderWindowInteractor.SetRenderWindow(renderWindow)


    # renderer.AddActor(actor)
    renderer.SetBackground((0,0,0))
    renderWindow.SetSize(1000,1000)


    renderWindow.Render()
    renderWindowInteractor.Start()
    

def work_on_image(image):
    frame_0 = np.array(image.frames(C=0))
    frame_1 = np.array(image.frames(C=1))
    frame_2 = np.array(image.frames(C=2))
    frame_3 = np.array(image.frames(C=3))
    
    # create a new frame
    new_frame = np.where((frame_0 > 0) & (frame_1 > 0) & (frame_2 > 0), np.maximum(np.maximum(frame_0, frame_1), frame_2), 0)
    
    if boolSave:
        new_image = new_image = np.concatenate((np.expand_dims(frame_0, axis=1),
                            np.expand_dims(frame_1, axis=1),
                            np.expand_dims(frame_2, axis=1),
                            np.expand_dims(frame_3, axis=1),
                            np.expand_dims(new_frame, axis=1)), axis=1)
        tiff.imwrite("./save_tiff.tif", new_image, new_image.reshape(-1,
                            new_image.shape[2], new_image.shape[3]))
    if boolShow:
        display_image(image, new_frame)

def main(path):
    project = liffile.LifFile(path)
    work_on_image(project.images[0])

if __name__ == "__main__":
    main(file_path)